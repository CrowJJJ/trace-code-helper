"""
Trace Code Helper - 核心整合模組

將所有元件整合在一起，提供完整的程式碼追蹤功能：
1. 自然語言查詢 → RAG 定位 Entry Point
2. AST 解析 → 建立呼叫圖
3. 路徑追蹤 → 找出相關的呼叫路徑
4. 視覺化 → 產生路徑圖
"""

from typing import List, Dict, Optional, Tuple
from pathlib import Path
import json
import networkx as nx

from ast_analyzer.simple_parser import SimpleASTParser
from ast_analyzer.call_graph_builder import CallGraphBuilder
from ast_analyzer.variable_tracker import VariableTracker
from rag_retriever.simple_rag import SimpleRAG


class TraceCodeHelper:
    """程式碼追蹤助手（核心整合類別）"""
    
    def __init__(self):
        self.parser = SimpleASTParser()
        self.rag = SimpleRAG()
        self.call_graph_builder = None
        self.variable_tracker = None
        self.indexed = False
    
    def index_project(self, project_dir: str) -> bool:
        """
        索引整個專案
        
        Args:
            project_dir: 專案目錄路徑
            
        Returns:
            是否成功
        """
        print(f"[*] 開始索引專案: {project_dir}")
        print("=" * 60)
        
        # 1. AST 解析
        print("[1] 解析 Python 檔案...")
        results = self.parser.parse_directory(project_dir)
        success_count = sum(results.values())
        total_count = len(results)
        
        if success_count == 0:
            print("[ERROR] 沒有成功解析任何檔案")
            return False
        
        print(f"   [OK] 成功解析 {success_count}/{total_count} 個檔案")
        print(f"   [INFO] 找到 {len(self.parser.functions)} 個函數")
        
        # 2. 建立 Call Graph
        print("\n[2] 建立呼叫圖...")
        self.call_graph_builder = CallGraphBuilder(self.parser)
        graph = self.call_graph_builder.build_global_graph()
        print(f"   [OK] 呼叫圖建立完成")
        print(f"   [INFO] {graph.number_of_nodes()} 個節點, {graph.number_of_edges()} 條邊")
        
        # 3. RAG 索引
        print("\n[3] 建立語義索引...")
        self.rag.index_functions(self.parser)
        print(f"   [OK] 語義索引建立完成")
        
        # 4. 建立變數追蹤器
        print("\n[4] 初始化變數追蹤器...")
        self.variable_tracker = VariableTracker(self.parser, self.call_graph_builder)
        print(f"   [OK] 變數追蹤器就緒")
        
        self.indexed = True
        print("\n" + "=" * 60)
        print("[OK] 專案索引完成!")
        return True
    
    def trace_by_query(
        self, 
        query: str, 
        max_entry_points: int = 3,
        max_depth: int = 5,
        show_visualization: bool = True
    ) -> Dict:
        """
        根據自然語言查詢，追蹤相關的程式碼路徑
        
        Args:
            query: 自然語言查詢（例如："使用者登入的流程"）
            max_entry_points: 最多考慮幾個 Entry Point
            max_depth: 追蹤深度
            show_visualization: 是否產生視覺化圖片
            
        Returns:
            追蹤結果（包含 entry_points, paths, graph_file 等）
        """
        if not self.indexed:
            print("[WARN] 尚未索引專案，請先呼叫 index_project()")
            return {}
        
        print(f"\n[*] 查詢: '{query}'")
        print("=" * 60)
        
        # 1. RAG 檢索 Entry Points
        print("[1] 尋找相關的 Entry Point...")
        search_results = self.rag.search(query, top_k=max_entry_points)
        
        if not search_results:
            print("   [ERROR] 找不到相關的函數")
            return {}
        
        entry_points = []
        for chunk, score in search_results:
            if score > 0.1:  # 過濾低分結果
                entry_points.append(chunk.func_name)
                print(f"   [OK] {chunk.func_name} (相似度: {score:.3f})")
        
        if not entry_points:
            print("   [WARN] 沒有找到足夠相關的函數")
            return {}
        
        # 2. 建立局部呼叫圖（合併多個 Entry Points）
        print(f"\n[2] 建立局部呼叫圖（深度: {max_depth}）...")
        
        # 分別為每個 Entry Point 建立局部圖，然後合併
        local_graph = nx.DiGraph()
        
        for entry_point in entry_points:
            sub_graph = self.call_graph_builder.build_local_graph(
                entry_point=entry_point,
                max_depth=max_depth,
                direction='both'
            )
            # 合併子圖
            local_graph = nx.compose(local_graph, sub_graph)
        
        print(f"   [OK] 找到 {local_graph.number_of_nodes()} 個相關函數")
        print(f"   [INFO] {local_graph.number_of_edges()} 條呼叫關係")
        
        # 3. 列出所有相關函數
        print("\n[3] 相關函數列表:")
        for node in sorted(local_graph.nodes()):
            func_info = self.parser.functions.get(node)
            if func_info:
                file_name = Path(func_info.file).name
                print(f"   - {node:30s} @ {file_name}:{func_info.line}")
        
        # 4. 視覺化
        graph_file = None
        if show_visualization:
            print("\n[4] 產生視覺化圖片...")
            output_dir = Path("output")
            output_dir.mkdir(exist_ok=True)
            
            # 產生安全的檔名
            safe_query = "".join(c if c.isalnum() or c in [' ', '_'] else '_' for c in query)
            safe_query = safe_query.replace(' ', '_')[:30]
            graph_file = output_dir / f"trace_{safe_query}.png"
            
            try:
                # 用 Entry Points 作為要高亮的節點（當作路徑）
                self.call_graph_builder.visualize_graph(
                    local_graph,
                    highlight_path=entry_points,
                    output_file=str(graph_file)
                )
                print(f"   [OK] 圖片已儲存: {graph_file}")
            except Exception as e:
                print(f"   [WARN] 視覺化失敗: {e}")
                graph_file = None
        
        # 5. 回傳結果
        result = {
            'query': query,
            'entry_points': entry_points,
            'search_results': [
                {
                    'function': chunk.func_name,
                    'score': score,
                    'file': chunk.file,
                    'line': chunk.line
                }
                for chunk, score in search_results
            ],
            'related_functions': list(local_graph.nodes()),
            'num_functions': local_graph.number_of_nodes(),
            'num_calls': local_graph.number_of_edges(),
            'graph_file': str(graph_file) if graph_file else None
        }
        
        return result
    
    def trace_path(
        self,
        source: str,
        target: str,
        find_all: bool = False
    ) -> Dict:
        """
        追蹤兩個函數之間的呼叫路徑
        
        Args:
            source: 起點函數名稱
            target: 終點函數名稱
            find_all: 是否找出所有路徑（否則只找最短路徑）
            
        Returns:
            路徑資訊
        """
        if not self.indexed:
            print("[WARN] 尚未索引專案，請先呼叫 index_project()")
            return {}
        
        print(f"\n[*] 追蹤路徑: {source} -> {target}")
        print("=" * 60)
        
        if source not in self.parser.functions:
            print(f"[ERROR] 找不到函數: {source}")
            return {}
        
        if target not in self.parser.functions:
            print(f"[ERROR] 找不到函數: {target}")
            return {}
        
        # 尋找路徑
        if find_all:
            paths = self.call_graph_builder.find_path(source, target)
            print(f"[OK] 找到 {len(paths)} 條路徑")
        else:
            path = self.call_graph_builder.get_shortest_path(source, target)
            paths = [path] if path else []
            if paths:
                print(f"[OK] 找到最短路徑: 長度 {len(path) - 1}")
            else:
                print(f"[WARN] 找不到從 {source} 到 {target} 的路徑")
        
        # 顯示路徑
        for i, path in enumerate(paths, 1):
            print(f"\n路徑 {i}:")
            for j, func in enumerate(path):
                func_info = self.parser.functions.get(func)
                indent = "  " * j
                if func_info:
                    file_name = Path(func_info.file).name
                    print(f"{indent}└─ {func} @ {file_name}:{func_info.line}")
                else:
                    print(f"{indent}└─ {func}")
        
        # 視覺化
        output_dir = Path("output")
        output_dir.mkdir(exist_ok=True)
        graph_file = output_dir / f"path_{source}_to_{target}.png"
        
        if paths and len(paths) > 0:
            try:
                # 建立包含路徑的局部圖
                path_graph = nx.DiGraph()
                for path in paths[:1]:  # 只視覺化第一條路徑
                    for i in range(len(path) - 1):
                        path_graph.add_edge(path[i], path[i+1])
                
                self.call_graph_builder.visualize_graph(
                    path_graph,
                    highlight_path=paths[0],
                    output_file=str(graph_file)
                )
                print(f"\n[OK] 路徑圖已儲存: {graph_file}")
            except Exception as e:
                print(f"[WARN] 視覺化失敗: {e}")
                graph_file = None
        
        return {
            'source': source,
            'target': target,
            'paths': paths,
            'num_paths': len(paths),
            'graph_file': str(graph_file) if graph_file and paths else None
        }
    
    def get_function_summary(self, func_name: str) -> Dict:
        """取得函數摘要資訊"""
        if not self.indexed:
            print("[WARN] 尚未索引專案")
            return {}
        
        func_info = self.parser.functions.get(func_name)
        if not func_info:
            print(f"[ERROR] 找不到函數: {func_name}")
            return {}
        
        # 找出呼叫與被呼叫關係
        calls = list(self.parser.call_graph.get(func_name, set()))
        called_by = [
            caller for caller, callees in self.parser.call_graph.items()
            if func_name in callees
        ]
        
        return {
            'name': func_name,
            'file': func_info.file,
            'line': func_info.line,
            'params': func_info.params,
            'calls': calls,
            'called_by': called_by
        }
    
    def trace_variable(
        self,
        variable: str,
        source_func: str,
        target_func: Optional[str] = None,
        max_depth: int = 5,
        show_visualization: bool = False
    ) -> Dict:
        """
        追蹤變數在函數間的流向
        
        Args:
            variable: 變數名稱
            source_func: 起始函數
            target_func: 目標函數（可選）
            max_depth: 最大追蹤深度
            show_visualization: 是否產生視覺化圖片
            
        Returns:
            變數追蹤結果
        """
        if not self.indexed:
            print("[WARN] 尚未索引專案，請先呼叫 index_project()")
            return {}
        
        if not self.variable_tracker:
            print("[ERROR] 變數追蹤器未初始化")
            return {}
        
        # 執行追蹤
        trace_result = self.variable_tracker.trace_variable(
            variable=variable,
            source_func=source_func,
            target_func=target_func,
            max_depth=max_depth
        )
        
        # 產生視覺化
        graph_file = None
        if show_visualization and trace_result.success and trace_result.trace_path:
            graph_file = self.variable_tracker.visualize_variable_trace(trace_result)
        
        # 轉換為字典格式
        return {
            'variable': trace_result.variable,
            'source_func': trace_result.source_func,
            'target_func': trace_result.target_func,
            'success': trace_result.success,
            'num_locations': len(trace_result.trace_path),
            'graph_file': graph_file,
            'trace_path': [
                {
                    'var_name': loc.var_name,
                    'func_name': loc.func_name,
                    'file': Path(loc.file).name,
                    'line': loc.line,
                    'type': loc.location_type,
                    'context': loc.context
                }
                for loc in trace_result.trace_path
            ]
        }
    
    def get_variable_summary(self, func_name: str, variable: str) -> Dict:
        """
        取得變數在特定函數中的摘要資訊
        
        Args:
            func_name: 函數名稱
            variable: 變數名稱
            
        Returns:
            變數摘要資訊
        """
        if not self.indexed:
            print("[WARN] 尚未索引專案")
            return {}
        
        if not self.variable_tracker:
            print("[ERROR] 變數追蹤器未初始化")
            return {}
        
        return self.variable_tracker.get_variable_summary(func_name, variable)
    
    def list_function_variables(self, func_name: str) -> Dict:
        """
        列出函數中的所有變數
        
        Args:
            func_name: 函數名稱
            
        Returns:
            所有變數的摘要資訊
        """
        if not self.indexed:
            print("[WARN] 尚未索引專案")
            return {}
        
        if not self.variable_tracker:
            print("[ERROR] 變數追蹤器未初始化")
            return {}
        
        return self.variable_tracker.list_all_variables(func_name)


# ============================================================
# 測試程式
# ============================================================

if __name__ == "__main__":
    from pathlib import Path
    
    # 建立助手
    helper = TraceCodeHelper()
    
    # 索引範例專案
    example_dir = Path(__file__).parent.parent / "examples" / "user_management_system"
    helper.index_project(str(example_dir))
    
    # 測試查詢
    print("\n" + "=" * 60)
    print("[TEST 1] 自然語言查詢")
    print("=" * 60)
    
    result = helper.trace_by_query(
        query="使用者登入",
        max_entry_points=2,
        max_depth=3,
        show_visualization=True
    )
    
    # 測試路徑追蹤
    print("\n" + "=" * 60)
    print("[TEST 2] 路徑追蹤")
    print("=" * 60)
    
    result = helper.trace_path(
        source="authenticate",
        target="query_db",
        find_all=False
    )
    
    # 測試函數摘要
    print("\n" + "=" * 60)
    print("[TEST 3] 函數摘要")
    print("=" * 60)
    
    summary = helper.get_function_summary("authenticate")
    if summary:
        print(f"\n函數: {summary['name']}")
        print(f"檔案: {Path(summary['file']).name}:{summary['line']}")
        print(f"參數: {', '.join(summary['params'])}")
        print(f"呼叫: {', '.join(summary['calls'])}")
        print(f"被呼叫: {', '.join(summary['called_by'])}")
    
    # 測試變數追蹤
    print("\n" + "=" * 60)
    print("[TEST 4] 變數追蹤")
    print("=" * 60)
    
    variable_trace = helper.trace_variable(
        variable="user_id",
        source_func="authenticate",
        target_func="query_db",
        max_depth=3
    )
    
    if variable_trace:
        print(f"變數: {variable_trace['variable']}")
        print(f"起始函數: {variable_trace['source_func']}")
        print(f"目標函數: {variable_trace['target_func']}")
        print(f"成功: {variable_trace['success']}")
        print(f"追蹤位置數: {variable_trace['num_locations']}")
        print("追蹤路徑:")
        for loc in variable_trace['trace_path']:
            print(f" - {loc['var_name']} 在 {loc['func_name']} 中 ({loc['file']}:{loc['line']})")
    
    # 列出函數中的所有變數
    print("\n" + "=" * 60)
    print("[TEST 5] 列出函數變數")
    print("=" * 60)
    
    variables = helper.list_function_variables("authenticate")
    if variables:
        print(f"函數 'authenticate' 中的變數:")
        for var_name, var_info in variables.items():
            print(f" - {var_name}: {var_info}")
    
    # 取得特定變數的摘要資訊
    print("\n" + "=" * 60)
    print("[TEST 6] 變數摘要資訊")
    print("=" * 60)
    
    var_summary = helper.get_variable_summary("authenticate", "user_id")
    if var_summary:
        print(f"變數: {var_summary['name']}")
        print(f"類型: {var_summary['type']}")
        print(f"初始值: {var_summary['initial_value']}")
        print(f"最終值: {var_summary['final_value']}")
        print(f"使用次數: {var_summary['usage_count']}")
