"""
變數追蹤模組 - 追蹤變數的定義、使用與傳遞

這個模組實作 Def-Use Chain 分析，用於：
1. 識別變數定義點 (DEF)
2. 識別變數使用點 (USE)
3. 追蹤參數傳遞
4. 追蹤返回值
5. 跨函數追蹤變數流向
"""

import ast
from typing import Dict, List, Set, Optional, Tuple
from dataclasses import dataclass
from pathlib import Path

from .simple_parser import SimpleASTParser, FunctionInfo
from .call_graph_builder import CallGraphBuilder


@dataclass
class VarLocation:
    """變數位置資訊"""
    var_name: str
    func_name: str
    file: str
    line: int
    location_type: str  # 'def', 'use', 'param', 'return'
    context: str  # 程式碼上下文


@dataclass
class VarTrace:
    """變數追蹤結果"""
    variable: str
    source_func: str
    target_func: str
    trace_path: List[VarLocation]
    success: bool


class VariableAnalyzer(ast.NodeVisitor):
    """AST 訪問器 - 分析單一函數內的變數定義與使用"""
    
    def __init__(self, func_name: str, file_path: str, source_code: str):
        self.func_name = func_name
        self.file_path = file_path
        self.source_lines = source_code.split('\n')
        
        self.definitions: List[VarLocation] = []  # 變數定義
        self.uses: List[VarLocation] = []  # 變數使用
        self.params: List[str] = []  # 函數參數
        self.returns: List[VarLocation] = []  # 返回值
        
        self.current_scope_defs: Set[str] = set()  # 當前作用域的定義
    
    def visit_FunctionDef(self, node: ast.FunctionDef):
        """訪問函數定義"""
        # 記錄參數
        for arg in node.args.args:
            param_name = arg.arg
            self.params.append(param_name)
            self.current_scope_defs.add(param_name)
            
            # 參數也算是一種定義
            self.definitions.append(VarLocation(
                var_name=param_name,
                func_name=self.func_name,
                file=self.file_path,
                line=node.lineno,
                location_type='param',
                context=f"def {self.func_name}(...{param_name}...)"
            ))
        
        # 繼續訪問函數體
        for stmt in node.body:
            self.visit(stmt)
    
    def visit_Assign(self, node: ast.Assign):
        """訪問賦值語句 - 這是變數定義"""
        for target in node.targets:
            if isinstance(target, ast.Name):
                var_name = target.id
                self.current_scope_defs.add(var_name)
                
                # 取得程式碼上下文
                context = self._get_line_context(node.lineno)
                
                self.definitions.append(VarLocation(
                    var_name=var_name,
                    func_name=self.func_name,
                    file=self.file_path,
                    line=node.lineno,
                    location_type='def',
                    context=context
                ))
        
        # 繼續訪問右側表達式（可能有變數使用）
        self.visit(node.value)
    
    def visit_AugAssign(self, node: ast.AugAssign):
        """訪問增量賦值（如 x += 1）"""
        if isinstance(node.target, ast.Name):
            var_name = node.target.id
            # 增量賦值既是使用也是定義
            context = self._get_line_context(node.lineno)
            
            self.uses.append(VarLocation(
                var_name=var_name,
                func_name=self.func_name,
                file=self.file_path,
                line=node.lineno,
                location_type='use',
                context=context
            ))
            
            self.definitions.append(VarLocation(
                var_name=var_name,
                func_name=self.func_name,
                file=self.file_path,
                line=node.lineno,
                location_type='def',
                context=context
            ))
        
        self.visit(node.value)
    
    def visit_Return(self, node: ast.Return):
        """訪問返回語句"""
        if node.value:
            context = self._get_line_context(node.lineno)
            
            # 如果返回的是變數
            if isinstance(node.value, ast.Name):
                var_name = node.value.id
                self.returns.append(VarLocation(
                    var_name=var_name,
                    func_name=self.func_name,
                    file=self.file_path,
                    line=node.lineno,
                    location_type='return',
                    context=context
                ))
                
                # 返回時使用了這個變數
                self.uses.append(VarLocation(
                    var_name=var_name,
                    func_name=self.func_name,
                    file=self.file_path,
                    line=node.lineno,
                    location_type='use',
                    context=context
                ))
            
            # 訪問返回值表達式
            self.visit(node.value)
    
    def visit_Name(self, node: ast.Name):
        """訪問變數名稱 - 這是變數使用"""
        if isinstance(node.ctx, ast.Load):  # 只記錄讀取操作
            var_name = node.id
            context = self._get_line_context(node.lineno)
            
            self.uses.append(VarLocation(
                var_name=var_name,
                func_name=self.func_name,
                file=self.file_path,
                line=node.lineno,
                location_type='use',
                context=context
            ))
    
    def _get_line_context(self, lineno: int) -> str:
        """取得某行的程式碼內容"""
        if 1 <= lineno <= len(self.source_lines):
            return self.source_lines[lineno - 1].strip()
        return ""


class VariableTracker:
    """變數追蹤器 - 跨函數追蹤變數流向"""
    
    def __init__(self, parser: SimpleASTParser, call_graph_builder: CallGraphBuilder):
        self.parser = parser
        self.call_graph_builder = call_graph_builder
        
        # 快取每個函數的變數分析結果
        self.func_var_info: Dict[str, VariableAnalyzer] = {}
    
    def analyze_function(self, func_name: str) -> Optional[VariableAnalyzer]:
        """分析單一函數的變數定義與使用"""
        # 檢查快取
        if func_name in self.func_var_info:
            return self.func_var_info[func_name]
        
        # 取得函數資訊
        func_info = self.parser.functions.get(func_name)
        if not func_info:
            return None
        
        # 讀取原始碼
        try:
            with open(func_info.file, 'r', encoding='utf-8') as f:
                source_code = f.read()
            
            # 解析 AST
            tree = ast.parse(source_code, filename=func_info.file)
            
            # 找到目標函數節點
            for node in ast.walk(tree):
                if isinstance(node, ast.FunctionDef) and node.name == func_name:
                    # 建立分析器
                    analyzer = VariableAnalyzer(func_name, func_info.file, source_code)
                    analyzer.visit_FunctionDef(node)
                    
                    # 快取結果
                    self.func_var_info[func_name] = analyzer
                    return analyzer
            
            return None
        
        except Exception as e:
            print(f"[ERROR] 分析函數 {func_name} 失敗: {e}")
            return None
    
    def trace_variable(
        self,
        variable: str,
        source_func: str,
        target_func: Optional[str] = None,
        max_depth: int = 5
    ) -> VarTrace:
        """
        追蹤變數在函數間的流向
        
        Args:
            variable: 變數名稱
            source_func: 起始函數
            target_func: 目標函數（可選）
            max_depth: 最大追蹤深度
            
        Returns:
            變數追蹤結果
        """
        print(f"\n[*] 追蹤變數: '{variable}' 從 {source_func}")
        if target_func:
            print(f"    目標函數: {target_func}")
        print("=" * 60)
        
        trace_path: List[VarLocation] = []
        
        # 1. 分析起始函數
        print(f"\n[1] 分析起始函數: {source_func}")
        source_analyzer = self.analyze_function(source_func)
        
        if not source_analyzer:
            print(f"[ERROR] 無法分析函數: {source_func}")
            return VarTrace(variable, source_func, target_func or "", [], False)
        
        # 找出變數的所有定義和使用
        var_defs = [loc for loc in source_analyzer.definitions if loc.var_name == variable]
        var_uses = [loc for loc in source_analyzer.uses if loc.var_name == variable]
        var_returns = [loc for loc in source_analyzer.returns if loc.var_name == variable]
        
        if not var_defs and not var_uses:
            print(f"[WARN] 在 {source_func} 中找不到變數 '{variable}'")
            return VarTrace(variable, source_func, target_func or "", [], False)
        
        # 顯示定義點
        for loc in var_defs:
            print(f"   [DEF] 第 {loc.line} 行: {loc.context}")
            trace_path.append(loc)
        
        # 顯示使用點
        for loc in var_uses[:3]:  # 只顯示前 3 個
            print(f"   [USE] 第 {loc.line} 行: {loc.context}")
            if loc not in trace_path:
                trace_path.append(loc)
        
        # 顯示返回值
        for loc in var_returns:
            print(f"   [RETURN] 第 {loc.line} 行: {loc.context}")
            if loc not in trace_path:
                trace_path.append(loc)
        
        # 2. 如果有目標函數，追蹤函數間的傳遞
        if target_func:
            print(f"\n[2] 追蹤到目標函數: {target_func}")
            
            # 找出從 source 到 target 的路徑
            path = self.call_graph_builder.get_shortest_path(source_func, target_func)
            
            if not path:
                print(f"[WARN] 找不到從 {source_func} 到 {target_func} 的呼叫路徑")
                return VarTrace(variable, source_func, target_func, trace_path, False)
            
            print(f"   [INFO] 呼叫路徑: {' -> '.join(path)}")
            
            # 追蹤每個函數間的參數傳遞
            for i in range(len(path) - 1):
                caller = path[i]
                callee = path[i + 1]
                
                print(f"\n   [*] 追蹤: {caller} -> {callee}")
                
                # 分析被呼叫函數
                callee_analyzer = self.analyze_function(callee)
                if callee_analyzer:
                    # 找出參數定義
                    for param_loc in callee_analyzer.definitions:
                        if param_loc.location_type == 'param':
                            print(f"      [PARAM] {param_loc.var_name} @ 第 {param_loc.line} 行")
                            trace_path.append(param_loc)
                    
                    # 找出變數使用
                    callee_uses = [loc for loc in callee_analyzer.uses if loc.var_name == variable]
                    for use_loc in callee_uses[:2]:
                        print(f"      [USE] 第 {use_loc.line} 行: {use_loc.context}")
                        if use_loc not in trace_path:
                            trace_path.append(use_loc)
            
            print(f"\n[OK] 追蹤完成，共 {len(trace_path)} 個位置")
            return VarTrace(variable, source_func, target_func, trace_path, True)
        
        else:
            # 只分析單一函數
            print(f"\n[OK] 分析完成，共 {len(trace_path)} 個位置")
            return VarTrace(variable, source_func, "", trace_path, True)
    
    def get_variable_summary(self, func_name: str, variable: str) -> Dict:
        """取得變數在特定函數中的摘要資訊"""
        analyzer = self.analyze_function(func_name)
        if not analyzer:
            return {}
        
        var_defs = [loc for loc in analyzer.definitions if loc.var_name == variable]
        var_uses = [loc for loc in analyzer.uses if loc.var_name == variable]
        var_returns = [loc for loc in analyzer.returns if loc.var_name == variable]
        
        return {
            'variable': variable,
            'function': func_name,
            'definitions': len(var_defs),
            'uses': len(var_uses),
            'returns': len(var_returns),
            'def_locations': [f"第 {loc.line} 行" for loc in var_defs],
            'use_locations': [f"第 {loc.line} 行" for loc in var_uses],
            'return_locations': [f"第 {loc.line} 行" for loc in var_returns]
        }
    
    def list_all_variables(self, func_name: str) -> Dict[str, Dict]:
        """列出函數中的所有變數"""
        analyzer = self.analyze_function(func_name)
        if not analyzer:
            return {}
        
        # 蒐集所有變數名稱
        all_vars = set()
        for loc in analyzer.definitions + analyzer.uses:
            all_vars.add(loc.var_name)
        
        # 為每個變數建立摘要
        result = {}
        for var in sorted(all_vars):
            result[var] = self.get_variable_summary(func_name, var)
        
        return result
    
    def visualize_variable_trace(
        self,
        trace_result: VarTrace,
        output_file: Optional[str] = None
    ) -> Optional[str]:
        """
        視覺化變數追蹤結果
        
        Args:
            trace_result: 變數追蹤結果
            output_file: 輸出檔案路徑（可選）
            
        Returns:
            輸出檔案路徑，如果失敗則為 None
        """
        if not trace_result.success or not trace_result.trace_path:
            return None
        
        try:
            import matplotlib.pyplot as plt
            import matplotlib.patches as mpatches
            from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
            
            # 設定中文字體
            plt.rcParams['font.sans-serif'] = ['Microsoft JhengHei', 'Microsoft YaHei', 'SimHei', 'Arial Unicode MS']
            plt.rcParams['axes.unicode_minus'] = False
            
            # 建立圖形
            fig, ax = plt.subplots(figsize=(14, 10))
            ax.set_xlim(0, 10)
            ax.set_ylim(0, 10)
            ax.axis('off')
            
            # 標題
            title = f"Variable Trace: '{trace_result.variable}'"
            if trace_result.target_func:
                title += f"\nFrom {trace_result.source_func} to {trace_result.target_func}"
            else:
                title += f"\nIn function: {trace_result.source_func}"
            
            ax.text(5, 9.5, title, ha='center', va='top', 
                   fontsize=16, fontweight='bold',
                   family='monospace',
                   bbox=dict(boxstyle='round,pad=0.5', facecolor='lightblue', alpha=0.8))
            
            # 按函數分組
            func_groups = {}
            for loc in trace_result.trace_path:
                if loc.func_name not in func_groups:
                    func_groups[loc.func_name] = []
                func_groups[loc.func_name].append(loc)
            
            # 顏色映射
            type_colors = {
                'param': '#FFE5B4',  # 淺橙色
                'def': '#B4E5FF',    # 淺藍色
                'use': '#D4FFB4',    # 淺綠色
                'return': '#FFB4E5'  # 淺粉色
            }
            
            type_labels = {
                'param': 'PARAM (Parameter)',
                'def': 'DEF (Define)',
                'use': 'USE (Usage)',
                'return': 'RETURN (Return)'
            }
            
            # 繪製每個函數的變數追蹤
            y_pos = 8.5
            func_names = list(func_groups.keys())
            
            for func_idx, func_name in enumerate(func_names):
                locations = func_groups[func_name]
                
                # 函數標題框
                func_box = FancyBboxPatch(
                    (0.5, y_pos - 0.3), 9, 0.5,
                    boxstyle="round,pad=0.05",
                    edgecolor='darkblue',
                    facecolor='lightcyan',
                    linewidth=2
                )
                ax.add_patch(func_box)
                
                ax.text(5, y_pos, f"Function: {func_name}", 
                       ha='center', va='center',
                       fontsize=12, fontweight='bold',
                       family='monospace')
                
                y_pos -= 0.8
                
                # 繪製變數位置
                for loc_idx, loc in enumerate(locations[:10]):  # 最多顯示 10 個
                    loc_type = loc.location_type
                    color = type_colors.get(loc_type, '#E0E0E0')
                    label = type_labels.get(loc_type, loc_type.upper())
                    
                    # 位置框
                    loc_box = FancyBboxPatch(
                        (1, y_pos - 0.25), 8, 0.4,
                        boxstyle="round,pad=0.03",
                        edgecolor='gray',
                        facecolor=color,
                        alpha=0.7
                    )
                    ax.add_patch(loc_box)
                    
                    # 類型標籤
                    ax.text(1.5, y_pos, f"[{label.split()[0]}]",
                           ha='left', va='center',
                           fontsize=9, fontweight='bold',
                           family='monospace',
                           bbox=dict(boxstyle='round,pad=0.2', 
                                   facecolor='white', alpha=0.8))
                    
                    # 行號
                    ax.text(3, y_pos, f"Line {loc.line}",
                           ha='left', va='center', fontsize=9,
                           family='monospace')
                    
                    # 程式碼上下文（截短）
                    context = loc.context[:40] + "..." if len(loc.context) > 40 else loc.context
                    ax.text(4.5, y_pos, context,
                           ha='left', va='center', fontsize=8,
                           style='italic', color='darkgreen',
                           family='monospace')
                    
                    y_pos -= 0.5
                
                # 如果有更多位置未顯示
                if len(locations) > 10:
                    ax.text(5, y_pos, f"... {len(locations) - 10} more locations",
                           ha='center', va='center', fontsize=8, style='italic',
                           family='monospace')
                    y_pos -= 0.3
                
                # 函數間的箭頭
                if func_idx < len(func_names) - 1:
                    arrow = FancyArrowPatch(
                        (5, y_pos + 0.2), (5, y_pos - 0.3),
                        arrowstyle='->,head_width=0.4,head_length=0.4',
                        color='darkblue',
                        linewidth=2,
                        mutation_scale=20
                    )
                    ax.add_patch(arrow)
                    y_pos -= 0.5
            
            # 圖例
            legend_elements = [
                mpatches.Patch(facecolor=type_colors['param'], 
                             edgecolor='gray', label='PARAM (Parameter)'),
                mpatches.Patch(facecolor=type_colors['def'], 
                             edgecolor='gray', label='DEF (Define)'),
                mpatches.Patch(facecolor=type_colors['use'], 
                             edgecolor='gray', label='USE (Usage)'),
                mpatches.Patch(facecolor=type_colors['return'], 
                             edgecolor='gray', label='RETURN (Return value)')
            ]
            ax.legend(handles=legend_elements, loc='lower right', 
                     fontsize=9, framealpha=0.9, prop={'family': 'monospace'})
            
            # 儲存圖片
            if not output_file:
                from pathlib import Path
                output_dir = Path("output")
                output_dir.mkdir(exist_ok=True)
                
                # 產生安全的檔名
                safe_var = "".join(c if c.isalnum() else '_' for c in trace_result.variable)
                safe_func = "".join(c if c.isalnum() else '_' for c in trace_result.source_func)
                
                if trace_result.target_func:
                    safe_target = "".join(c if c.isalnum() else '_' for c in trace_result.target_func)
                    output_file = str(output_dir / f"var_{safe_var}_{safe_func}_to_{safe_target}.png")
                else:
                    output_file = str(output_dir / f"var_{safe_var}_in_{safe_func}.png")
            
            plt.tight_layout()
            plt.savefig(output_file, dpi=150, bbox_inches='tight', 
                       facecolor='white', edgecolor='none')
            plt.close()
            
            print(f"[OK] Variable trace diagram saved: {output_file}")
            return output_file
            
        except Exception as e:
            print(f"[WARN] 視覺化失敗: {e}")
            return None


# ============================================================
# 測試程式
# ============================================================

if __name__ == "__main__":
    from pathlib import Path
    
    print("[*] 變數追蹤模組測試")
    print("=" * 60)
    
    # 建立解析器
    parser = SimpleASTParser()
    example_dir = Path(__file__).parent.parent.parent / "examples" / "user_management_system"
    parser.parse_directory(str(example_dir))
    
    # 建立 Call Graph
    call_graph_builder = CallGraphBuilder(parser)
    call_graph_builder.build_global_graph()
    
    # 建立變數追蹤器
    tracker = VariableTracker(parser, call_graph_builder)
    
    # 測試 1: 分析單一函數
    print("\n" + "=" * 60)
    print("[TEST 1] 分析單一函數")
    print("=" * 60)
    
    result = tracker.trace_variable(
        variable="user_id",
        source_func="authenticate"
    )
    
    # 測試 2: 跨函數追蹤
    print("\n" + "=" * 60)
    print("[TEST 2] 跨函數追蹤")
    print("=" * 60)
    
    result = tracker.trace_variable(
        variable="user",
        source_func="authenticate",
        target_func="query_db"
    )
    
    # 測試 3: 變數摘要
    print("\n" + "=" * 60)
    print("[TEST 3] 變數摘要")
    print("=" * 60)
    
    summary = tracker.get_variable_summary("authenticate", "user_id")
    if summary:
        print(f"\n變數: {summary['variable']}")
        print(f"函數: {summary['function']}")
        print(f"定義次數: {summary['definitions']}")
        print(f"使用次數: {summary['uses']}")
        print(f"返回次數: {summary['returns']}")
    
    # 測試 4: 列出所有變數
    print("\n" + "=" * 60)
    print("[TEST 4] 列出所有變數")
    print("=" * 60)
    
    all_vars = tracker.list_all_variables("authenticate")
    print(f"\n找到 {len(all_vars)} 個變數:")
    for var_name in sorted(all_vars.keys()):
        var_info = all_vars[var_name]
        print(f"  - {var_name:15s} (定義: {var_info['definitions']}, 使用: {var_info['uses']})")
    
    # 測試 5: 變數追蹤視覺化
    print("\n" + "=" * 60)
    print("[TEST 5] 變數追蹤視覺化")
    print("=" * 60)
    
    trace_result = tracker.trace_variable(
        variable="user_id",
        source_func="authenticate",
        target_func="login"
    )
    
    if trace_result.success:
        tracker.visualize_variable_trace(trace_result)
