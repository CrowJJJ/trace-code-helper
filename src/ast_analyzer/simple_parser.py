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
    
    def __init__(self):
        self.functions: Dict[str, FunctionInfo] = {}
        self.call_graph: Dict[str, Set[str]] = {}  # caller -> [callees]
    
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
        """提取所有函數定義與呼叫關係"""
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef):
                self._process_function(node, filepath)
    
    def _process_function(self, node: ast.FunctionDef, filepath: str):
        """處理單一函數定義"""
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
