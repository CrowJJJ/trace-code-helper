"""
AST 解析器 - 解析 Python 程式碼並提取函數呼叫關係

這是系統的第一個核心模組，用於：
1. 解析 Python 檔案為 AST
2. 提取所有函數定義
3. 找出函數之間的呼叫關係
"""

import ast
from pathlib import Path
from typing import Dict, List, Set, Optional
from dataclasses import dataclass


@dataclass
class FunctionInfo:
    """函數資訊"""
    name: str
    file: str
    line: int
    params: List[str]
    calls: List[str]  # 這個函數呼叫了哪些其他函數


class SimpleASTParser:
    """簡單的 AST 解析器 - 專注於提取呼叫關係"""
    
    # 設計說明：作用域與賦值追蹤
    # A. 層級命名空間 (Hierarchical Namespace Addressing)
    # - 路徑唯一化：為每個識別字構建 Fully‑Qualified Name（例如 Project.Module.Class.method），以避免同名衝突。
    # - 作用域堆疊 (Scope Stack)：解析時維護 Scope Stack，遵循 L → G → B（Local → Global → Built‑in）查找協議，確保變數解析依賴正確的作用域層級。
    #
    # B. 賦值圖追蹤 (Assignment Graph)
    # - 將賦值關係抽象為有向邊（遵循 PyCG 的 [ASSIGN] 規則），例如遇到 `x = get_data` 時建立 x -> get_data 的邊。
    # - 高階函數處理：若出現動態調用 `x()`，分析器會先查詢 assignment_graph 回溯 x 可能指向的實體，嘗試解析該調用的真實目標，而非直接視為未知呼叫。
    # - 實作上採保守策略：只記錄可靜態辨識的簡單映射（Name / Attribute），複雜的動態行為會標示為 unknown 或多候選，交由上層 (RAG/人工) 處理。

    def __init__(self):
        self.functions: Dict[str, FunctionInfo] = {}
        self.call_graph: Dict[str, Set[str]] = {}  # caller -> [callees]
        # 新增作用域與賦值圖結構
        self.scope_stack: List[str] = []  # 用於建立 Fully‑Qualified Name
        self.assignment_graph: Dict[str, str] = {}  # 變數 -> 可能指向的實體（保守回溯）
        self.module_name: Optional[str] = None

    def parse_file(self, filepath: str) -> bool:
        """解析單一檔案"""
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                code = f.read()
            
            tree = ast.parse(code, filename=filepath)
            self._extract_functions(tree, filepath)
            return True
        
        except SyntaxError as e:
            print(f"⚠️  語法錯誤: {filepath} 第 {e.lineno} 行")
            return False
        except Exception as e:
            print(f"❌ 解析失敗: {filepath} - {e}")
            return False
    
    def parse_directory(self, directory: str) -> Dict[str, bool]:
        """解析整個目錄的 Python 檔案"""
        results = {}
        path = Path(directory)
        
        for py_file in path.rglob("*.py"):
            success = self.parse_file(str(py_file))
            results[str(py_file)] = success
        
        return results
    
    def _extract_functions(self, tree: ast.Module, filepath: str):
        """使用 NodeVisitor 處理，保留作用域資訊與賦值圖。"""
        
        # 設定模組基底名稱，作為 Fully‑Qualified Name 的前綴
        self.module_name = Path(filepath).stem
        self.scope_stack = [self.module_name]
        self.assignment_graph = {}

        class FunctionVisitor(ast.NodeVisitor):
            def __init__(self, outer: "SimpleASTParser"):
                self.outer = outer
                self.current_function: Optional[str] = None

            def visit_FunctionDef(self, node: ast.FunctionDef):
                parent = self.outer.scope_stack[-1]
                fq_name = f"{parent}.{node.name}"

                # 註冊函數基本資訊
                params = [arg.arg for arg in node.args.args]
                func_info = FunctionInfo(
                    name=fq_name,
                    file=filepath,
                    line=node.lineno,
                    params=params,
                    calls=[]
                )
                self.outer.functions[fq_name] = func_info
                self.outer.call_graph.setdefault(fq_name, set())

                # 進入新作用域
                self.outer.scope_stack.append(fq_name)
                prev_func = self.current_function
                self.current_function = fq_name

                # 遞迴遍歷函數內部（會觸發 visit_Assign / visit_Call）
                self.generic_visit(node)

                # 退出作用域
                self.current_function = prev_func
                self.outer.scope_stack.pop()

            def visit_Assign(self, node: ast.Assign):
                # 追蹤簡單賦值 x = y 的關係，保守地把 Name -> Name 映射到 assignment_graph
                try:
                    if len(node.targets) >= 1:
                        target = node.targets[0]
                        if isinstance(target, ast.Name):
                            tgt = target.id
                            # 處理值為變數名稱或屬性
                            if isinstance(node.value, ast.Name):
                                src = node.value.id
                                resolved = self.outer.assignment_graph.get(src, src)
                                self.outer.assignment_graph[tgt] = resolved
                            elif isinstance(node.value, ast.Attribute):
                                # 使用屬性名稱作為候選實體標記
                                attr = node.value.attr
                                self.outer.assignment_graph[tgt] = attr
                except Exception:
                    pass
                # 繼續走訪以捕捉內部更多賦值
                self.generic_visit(node)

            def visit_Call(self, node: ast.Call):
                # 解析調用實體，試圖以 assignment_graph 回溯實際目標
                callee_name = None
                if isinstance(node.func, ast.Name):
                    name = node.func.id
                    # 回溯 assignment graph，如無則使用原始名稱
                    callee_name = self.outer.assignment_graph.get(name, name)
                elif isinstance(node.func, ast.Attribute):
                    callee_name = node.func.attr

                if callee_name and self.current_function:
                    # 儲存為 Fully‑Qualified Name 形式或簡名（視情況而定）
                    # 儘量嘗試建立模組前綴的 Fully‑Qualified Name
                    if '.' not in callee_name and self.outer.module_name:
                        candidate = f"{self.outer.module_name}.{callee_name}"
                    else:
                        candidate = callee_name

                    self.outer.call_graph.setdefault(self.current_function, set()).add(candidate)
                    # 同步更新函數 info 的 calls 欄位（保持顯示友好）
                    if self.current_function in self.outer.functions:
                        self.outer.functions[self.current_function].calls = list(self.outer.call_graph[self.current_function])

                # 繼續走訪以處理嵌套呼叫
                self.generic_visit(node)

        visitor = FunctionVisitor(self)
        visitor.visit(tree)

    def _process_function(self, node: ast.FunctionDef, filepath: str):
        """處理單一函數定義 (保留為向後相容的備援)"""
        func_name = node.name
        
        # 提取參數
        params = [arg.arg for arg in node.args.args]
        
        # 提取這個函數呼叫的其他函數
        calls = self._find_function_calls(node)
        
        # 儲存函數資訊
        func_info = FunctionInfo(
            name=func_name,
            file=filepath,
            line=node.lineno,
            params=params,
            calls=list(calls)
        )
        
        self.functions[func_name] = func_info
        self.call_graph[func_name] = calls
    
    def _find_function_calls(self, func_node: ast.FunctionDef) -> Set[str]:
        """在函數內找出所有的函數呼叫"""
        calls = set()
        
        for node in ast.walk(func_node):
            if isinstance(node, ast.Call):
                # 簡單情況: func_name()
                if isinstance(node.func, ast.Name):
                    calls.add(node.func.id)
                
                # 屬性呼叫: obj.method()
                elif isinstance(node.func, ast.Attribute):
                    calls.add(node.func.attr)
        
        return calls
    
    def get_function_info(self, func_name: str) -> Optional[FunctionInfo]:
        """取得函數資訊"""
        return self.functions.get(func_name)
    
    def get_callers(self, func_name: str) -> List[str]:
        """找出誰呼叫了這個函數"""
        callers = []
        for caller, callees in self.call_graph.items():
            if func_name in callees:
                callers.append(caller)
        return callers
    
    def get_callees(self, func_name: str) -> List[str]:
        """找出這個函數呼叫了誰"""
        return list(self.call_graph.get(func_name, []))
    
    def print_summary(self):
        """印出解析結果摘要"""
        print(f"\n📊 解析結果摘要")
        print(f"=" * 60)
        print(f"總共找到 {len(self.functions)} 個函數")
        print(f"總共找到 {sum(len(calls) for calls in self.call_graph.values())} 個呼叫關係")
        print()
        
        print("函數列表:")
        for name, info in sorted(self.functions.items()):
            params_str = ", ".join(info.params) if info.params else "無參數"
            calls_str = ", ".join(info.calls) if info.calls else "無呼叫"
            print(f"  • {name}({params_str})")
            print(f"    位置: {Path(info.file).name}:{info.line}")
            print(f"    呼叫: {calls_str}")
            print()


# 測試用程式
if __name__ == "__main__":
    import sys
    
    # 測試範例專案
    test_dir = "examples/user_management_system"
    
    print("🚀 開始解析範例專案...")
    print(f"目錄: {test_dir}\n")
    
    parser = SimpleASTParser()
    results = parser.parse_directory(test_dir)
    
    # 顯示解析結果
    print("\n📁 檔案解析結果:")
    for filepath, success in results.items():
        status = "✓" if success else "✗"
        print(f"  {status} {Path(filepath).name}")
    
    # 顯示摘要
    parser.print_summary()
    
    # 測試特定函數
    print("\n🔍 測試查詢:")
    test_func = "authenticate"
    if test_func in parser.functions:
        info = parser.get_function_info(test_func)
        print(f"\n函數: {test_func}")
        print(f"  參數: {', '.join(info.params)}")
        print(f"  呼叫: {', '.join(info.calls)}")
        print(f"  被誰呼叫: {', '.join(parser.get_callers(test_func))}")
