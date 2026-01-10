"""
Call Graph 建構器 - 使用 NetworkX 建立呼叫圖

基於 AST 解析的結果，建構：
1. 全域 Call Graph（所有函數的呼叫關係）
2. 局部 Call Graph（從特定函數展開，指定深度）
3. 變數相關的過濾圖（只保留與特定變數相關的路徑）
"""

import networkx as nx
from typing import Dict, List, Set, Optional
from pathlib import Path
import matplotlib
matplotlib.use('Agg')  # 使用非互動式後端
import matplotlib.pyplot as plt


class CallGraphBuilder:
    """Call Graph 建構器"""
    
    def __init__(self, parser):
        """
        Args:
            parser: SimpleASTParser 實例
        """
        self.parser = parser
        self.global_graph = None
    
    def build_global_graph(self) -> nx.DiGraph:
        """建構全域 Call Graph"""
        G = nx.DiGraph()
        
        # 加入所有函數作為節點
        for func_name, func_info in self.parser.functions.items():
            G.add_node(func_name, **{
                'file': Path(func_info.file).name,
                'line': func_info.line,
                'params': func_info.params
            })
        
        # 加入所有呼叫關係作為邊
        for caller, callees in self.parser.call_graph.items():
            for callee in callees:
                # 只加入實際存在的函數（排除內建函數）
                if callee in self.parser.functions:
                    G.add_edge(caller, callee)
        
        self.global_graph = G
        return G
    
    def build_local_graph(self, entry_point: str, max_depth: int = 3, 
                         direction: str = "forward") -> nx.DiGraph:
        """
        建構局部 Call Graph
        
        Args:
            entry_point: 起始函數
            max_depth: 最大展開深度
            direction: "forward" (callees) 或 "backward" (callers)
        """
        if self.global_graph is None:
            self.build_global_graph()
        
        if entry_point not in self.global_graph:
            print(f"⚠️  函數 '{entry_point}' 不存在")
            return nx.DiGraph()
        
        local_graph = nx.DiGraph()
        visited = set()
        
        def bfs(node, depth):
            if depth > max_depth or node in visited:
                return
            
            visited.add(node)
            
            # 複製節點屬性
            if node in self.global_graph:
                local_graph.add_node(node, **self.global_graph.nodes[node])
            
            # 取得鄰居節點
            if direction == "forward":
                neighbors = list(self.global_graph.successors(node))
            else:
                neighbors = list(self.global_graph.predecessors(node))
            
            # 遞迴處理鄰居
            for neighbor in neighbors:
                local_graph.add_edge(node, neighbor)
                bfs(neighbor, depth + 1)
        
        bfs(entry_point, 0)
        return local_graph
    
    def find_path(self, source: str, target: str) -> List[List[str]]:
        """
        找出從 source 到 target 的所有路徑
        
        Returns:
            所有可能的路徑列表
        """
        if self.global_graph is None:
            self.build_global_graph()
        
        try:
            # 找出所有簡單路徑
            paths = list(nx.all_simple_paths(
                self.global_graph, 
                source, 
                target,
                cutoff=5  # 最多 5 層
            ))
            return paths
        except nx.NodeNotFound:
            print(f"⚠️  找不到函數: {source} 或 {target}")
            return []
    
    def get_shortest_path(self, source: str, target: str) -> Optional[List[str]]:
        """找出最短路徑"""
        if self.global_graph is None:
            self.build_global_graph()
        
        try:
            return nx.shortest_path(self.global_graph, source, target)
        except (nx.NodeNotFound, nx.NetworkXNoPath):
            return None
    
    def visualize_graph(self, graph: nx.DiGraph, 
                       highlight_path: Optional[List[str]] = None,
                       output_file: str = "call_graph.png"):
        """
        視覺化 Call Graph
        
        Args:
            graph: 要視覺化的圖
            highlight_path: 要高亮的路徑
            output_file: 輸出檔案名稱
        """
        plt.figure(figsize=(14, 10))
        
        # 使用分層布局
        try:
            pos = nx.spring_layout(graph, k=1, iterations=50)
        except:
            pos = nx.shell_layout(graph)
        
        # 預設節點顏色
        node_colors = []
        for node in graph.nodes():
            if highlight_path and node in highlight_path:
                node_colors.append('lightcoral')  # 路徑上的節點用紅色
            else:
                node_colors.append('lightblue')  # 其他節點用藍色
        
        # 畫節點
        nx.draw_networkx_nodes(graph, pos, 
                              node_color=node_colors,
                              node_size=2000,
                              alpha=0.9)
        
        # 畫邊
        edge_colors = []
        for edge in graph.edges():
            if highlight_path:
                # 檢查這條邊是否在路徑上
                is_in_path = False
                for i in range(len(highlight_path) - 1):
                    if edge == (highlight_path[i], highlight_path[i+1]):
                        is_in_path = True
                        break
                edge_colors.append('red' if is_in_path else 'gray')
            else:
                edge_colors.append('gray')
        
        nx.draw_networkx_edges(graph, pos,
                              edge_color=edge_colors,
                              width=2,
                              alpha=0.6,
                              arrows=True,
                              arrowsize=20)
        
        # 畫標籤
        nx.draw_networkx_labels(graph, pos, 
                               font_size=10,
                               font_weight='bold')
        
        plt.title(f"Call Graph ({graph.number_of_nodes()} nodes, {graph.number_of_edges()} edges)",
                 fontsize=14, fontweight='bold')
        plt.axis('off')
        plt.tight_layout()
        plt.savefig(output_file, dpi=150, bbox_inches='tight')
        print(f"✓ 圖形已儲存: {output_file}")
        plt.close()
    
    def print_graph_stats(self, graph: nx.DiGraph, name: str = "Graph"):
        """印出圖的統計資訊"""
        print(f"\n📊 {name} 統計:")
        print(f"  節點數: {graph.number_of_nodes()}")
        print(f"  邊數: {graph.number_of_edges()}")
        
        if graph.number_of_nodes() > 0:
            # 找出最多被呼叫的函數
            in_degrees = dict(graph.in_degree())
            if in_degrees:
                most_called = max(in_degrees.items(), key=lambda x: x[1])
                print(f"  最多被呼叫: {most_called[0]} ({most_called[1]} 次)")
            
            # 找出呼叫最多函數的函數
            out_degrees = dict(graph.out_degree())
            if out_degrees:
                most_calling = max(out_degrees.items(), key=lambda x: x[1])
                print(f"  呼叫最多函數: {most_calling[0]} ({most_calling[1]} 個)")


# 測試程式
if __name__ == "__main__":
    from simple_parser import SimpleASTParser
    
    print("🚀 測試 Call Graph Builder\n")
    
    # Step 1: 解析程式碼
    print("Step 1: 解析範例專案...")
    parser = SimpleASTParser()
    parser.parse_directory("examples/user_management_system")
    print(f"✓ 找到 {len(parser.functions)} 個函數\n")
    
    # Step 2: 建構全域 Call Graph
    print("Step 2: 建構全域 Call Graph...")
    builder = CallGraphBuilder(parser)
    global_graph = builder.build_global_graph()
    builder.print_graph_stats(global_graph, "全域 Call Graph")
    
    # Step 3: 建構局部 Call Graph
    print("\nStep 3: 建構局部 Call Graph (從 main 展開, depth=3)...")
    local_graph = builder.build_local_graph("main", max_depth=3)
    builder.print_graph_stats(local_graph, "局部 Call Graph")
    
    reduction = 100 * (1 - local_graph.number_of_nodes() / global_graph.number_of_nodes())
    print(f"  節點減少: {reduction:.1f}%")
    
    # Step 4: 尋找路徑
    print("\nStep 4: 尋找路徑 (authenticate → save_to_database)...")
    paths = builder.find_path("authenticate", "save_to_database")
    
    if paths:
        print(f"✓ 找到 {len(paths)} 條路徑:")
        for i, path in enumerate(paths, 1):
            print(f"  路徑 {i}: {' → '.join(path)}")
    else:
        print("✗ 找不到路徑")
    
    # Step 5: 視覺化
    print("\nStep 5: 視覺化...")
    
    # 全域圖
    builder.visualize_graph(global_graph, 
                           output_file="global_call_graph.png")
    
    # 局部圖
    builder.visualize_graph(local_graph,
                           output_file="local_call_graph.png")
    
    # 帶路徑高亮的圖
    if paths:
        builder.visualize_graph(local_graph,
                               highlight_path=paths[0],
                               output_file="path_highlighted.png")
    
    print("\n✅ 測試完成!")
