"""
完整展示腳本 - 展現「意圖導向的 Trace Code Helper」

這個展示腳本將呈現：
1. 自然語言查詢 → RAG 定位 Entry Point
2. AST 分析 → 建立呼叫圖
3. 路徑追蹤 → 找出相關的函數呼叫鏈
4. 視覺化 → 產生路徑圖

適用於 1/17 Meeting 展示
"""

from pathlib import Path
import sys

# 加入 src 目錄到路徑
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from trace_helper import TraceCodeHelper

def print_header(title):
    """印出標題"""
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70)


def demo1_natural_language_query(helper):
    """展示 1: 自然語言查詢"""
    print_header("展示 1: 自然語言查詢 -> 自動找出相關程式碼")
    
    queries = [
        ("使用者登入流程", "展示如何理解「登入」這個意圖"),
        ("快取機制", "展示如何理解「快取」相關的功能"),
        ("資料庫查詢", "展示如何理解「資料庫」相關的操作"),
    ]
    
    for query, description in queries:
        print(f"\n[*] {description}")
        print(f"    查詢: '{query}'")
        print("-" * 70)
        
        result = helper.trace_by_query(
            query=query,
            max_entry_points=3,
            max_depth=3,
            show_visualization=True  # 產生視覺化圖片
        )
        
        if result:
            print(f"    [OK] 找到 {len(result['entry_points'])} 個 Entry Point:")
            for i, ep in enumerate(result['entry_points'][:3], 1):
                # 找出對應的搜尋結果
                for sr in result['search_results']:
                    if sr['function'] == ep:
                        print(f"         {i}. {ep:25s} (相似度: {sr['score']:.3f})")
                        break
            
            print(f"    [INFO] 展開後共 {result['num_functions']} 個相關函數")
            
            # 顯示圖片位置
            if result.get('graph_file'):
                print(f"    [OK] 圖片已儲存: {result['graph_file']}")


def demo2_path_tracing(helper):
    """展示 2: 路徑追蹤"""
    print_header("展示 2: 函數間的呼叫路徑追蹤")
    
    paths = [
        ("authenticate", "query_db", "從登入追蹤到資料庫查詢"),
        ("main", "insert_user", "從主程式追蹤到資料插入"),
    ]
    
    for source, target, description in paths:
        print(f"\n[*] {description}")
        print(f"    路徑: {source} -> {target}")
        print("-" * 70)
        
        result = helper.trace_path(
            source=source,
            target=target,
            find_all=False
        )
        
        if result and result['num_paths'] > 0:
            path = result['paths'][0]
            print(f"    [OK] 找到路徑 (長度: {len(path) - 1}):")
            for i, func in enumerate(path):
                summary = helper.get_function_summary(func)
                if summary:
                    indent = "         " + "  " * i
                    print(f"{indent}+-- {func}")
            
            # 顯示圖片位置
            if result.get('graph_file'):
                print(f"    [OK] 圖片已儲存: {result['graph_file']}")


def demo3_function_analysis(helper):
    """展示 3: 函數分析"""
    print_header("展示 3: 深入分析特定函數")
    
    functions = [
        ("authenticate", "登入函數"),
        ("query_db", "資料庫查詢函數"),
        ("cache_user_data", "快取函數"),
    ]
    
    for func_name, description in functions:
        print(f"\n[*] {description}: {func_name}")
        print("-" * 70)
        
        summary = helper.get_function_summary(func_name)
        
        if summary:
            print(f"    檔案: {Path(summary['file']).name}:{summary['line']}")
            print(f"    參數: {', '.join(summary['params']) if summary['params'] else '無'}")
            print(f"    呼叫: {', '.join(summary['calls'][:5]) if summary['calls'] else '無'}")
            if len(summary['calls']) > 5:
                print(f"          ... 還有 {len(summary['calls']) - 5} 個")
            print(f"    被呼叫: {', '.join(summary['called_by'][:5]) if summary['called_by'] else '無'}")
            if len(summary['called_by']) > 5:
                print(f"            ... 還有 {len(summary['called_by']) - 5} 個")


def demo4_visualization(helper):
    """展示 4: 視覺化總覽"""
    print_header("展示 4: 視覺化總覽")
    
    print("[*] 所有展示已自動產生視覺化圖片")
    print("-" * 70)
    
    # 列出所有產生的圖片
    output_dir = Path("output")
    if output_dir.exists():
        png_files = sorted(list(output_dir.glob("*.png")))
        
        if png_files:
            print(f"\n    [INFO] 共產生 {len(png_files)} 個圖片:")
            for i, png_file in enumerate(png_files, 1):
                file_size = png_file.stat().st_size / 1024  # KB
                print(f"      {i}. {png_file.name} ({file_size:.1f} KB)")
            
            # 自動開啟最後一個圖片（通常是最新的）
            if png_files:
                last_image = png_files[-1]
                print(f"\n    [*] 自動開啟最新圖片: {last_image.name}")
                try:
                    import os
                    os.startfile(str(last_image))  # Windows
                    print("    [OK] 圖片已開啟")
                except Exception as e:
                    print(f"    [INFO] 請手動開啟圖片檔案 ({e})")
        else:
            print("    [WARN] 沒有找到圖片檔案")
    else:
        print("    [WARN] output/ 目錄不存在")


def demo5_variable_tracking(helper):
    """展示 5: 變數追蹤（新功能）"""
    print_header("展示 5: 變數追蹤 (Def-Use Chain)")
    
    # 測試 1: 單一函數內的變數分析
    print("\n[TEST 1] 分析單一函數內的變數")
    print("-" * 70)
    
    print("\n[*] 列出 'authenticate' 函數中的所有變數:")
    all_vars = helper.list_function_variables("authenticate")
    
    if all_vars:
        print(f"    [INFO] 找到 {len(all_vars)} 個變數:\n")
        for var_name in sorted(all_vars.keys())[:8]:  # 只顯示前 8 個
            var_info = all_vars[var_name]
            print(f"      - {var_name:15s} (定義: {var_info['definitions']}, 使用: {var_info['uses']})")
        
        if len(all_vars) > 8:
            print(f"\n      ... 還有 {len(all_vars) - 8} 個變數")
    
    # 測試 2: 變數詳細摘要
    print("\n\n[TEST 2] 變數詳細摘要")
    print("-" * 70)
    
    print("\n[*] 分析變數 'user_id' 在 'authenticate' 函數中:")
    summary = helper.get_variable_summary("authenticate", "user_id")
    
    if summary:
        print(f"    變數名稱: {summary['variable']}")
        print(f"    所在函數: {summary['function']}")
        print(f"    定義次數: {summary['definitions']}")
        print(f"    使用次數: {summary['uses']}")
        print(f"    返回次數: {summary['returns']}")
        
        if summary['def_locations']:
            print(f"    定義位置: {', '.join(summary['def_locations'])}")
        if summary['return_locations']:
            print(f"    返回位置: {', '.join(summary['return_locations'])}")
    
    # 測試 3: 單一函數內的變數追蹤
    print("\n\n[TEST 3] 單一函數內的變數追蹤")
    print("-" * 70)
    
    print("\n[*] 追蹤變數 'user' 在 'authenticate' 函數中:")
    result = helper.trace_variable(
        variable="user",
        source_func="authenticate",
        show_visualization=True  # 產生視覺化圖片
    )
    
    if result and result['success']:
        print(f"\n    [OK] 追蹤成功，找到 {result['num_locations']} 個位置")
        print(f"\n    追蹤路徑:")
        
        for i, loc in enumerate(result['trace_path'][:10], 1):  # 顯示前 10 個
            type_label = {
                'def': 'DEF',
                'use': 'USE',
                'param': 'PARAM',
                'return': 'RETURN'
            }.get(loc['type'], loc['type'].upper())
            
            print(f"      {i:2d}. [{type_label:6s}] 第 {loc['line']:3d} 行 - {loc['context'][:50]}")
        
        if result['num_locations'] > 10:
            print(f"\n      ... 還有 {result['num_locations'] - 10} 個位置")
        
        # 顯示圖片位置
        if result.get('graph_file'):
            print(f"\n    [OK] 變數追蹤圖已儲存: {result['graph_file']}")
    
    # 測試 4: 跨函數追蹤
    print("\n\n[TEST 4] 跨函數變數追蹤")
    print("-" * 70)
    
    print("\n[*] 追蹤變數 'username' 從 'authenticate' 到 'query_db':")
    result = helper.trace_variable(
        variable="username",
        source_func="authenticate",
        target_func="query_db",
        show_visualization=True  # 產生視覺化圖片
    )
    
    if result and result['success']:
        print(f"\n    [OK] 跨函數追蹤成功")
        print(f"    起始函數: {result['source_func']}")
        print(f"    目標函數: {result['target_func']}")
        print(f"    追蹤位置: {result['num_locations']} 個")
        
        if result['trace_path']:
            print(f"\n    變數流向:")
            current_func = None
            
            for loc in result['trace_path'][:15]:  # 顯示前 15 個
                if loc['func_name'] != current_func:
                    current_func = loc['func_name']
                    print(f"\n      函數: {current_func}")
                
                type_label = {
                    'def': 'DEF',
                    'use': 'USE',
                    'param': 'PARAM',
                    'return': 'RETURN'
                }.get(loc['type'], loc['type'].upper())
                
                print(f"        [{type_label:6s}] 第 {loc['line']:3d} 行")
        
        # 顯示圖片位置
        if result.get('graph_file'):
            print(f"\n    [OK] 變數追蹤圖已儲存: {result['graph_file']}")
    else:
        print(f"    [INFO] 無法完成跨函數追蹤（可能沒有直接的呼叫路徑）")


def main():
    """主程式"""
    import sys
    import os
    
    # 設定 Windows CMD 編碼
    if sys.platform == 'win32':
        os.system('chcp 65001 > nul')  # 設定為 UTF-8
    
    print("=" * 70)
    print("  Trace Code Helper - 完整展示")
    print("  能夠理解意圖的程式碼追蹤助手")
    print("=" * 70)
    
    # 初始化
    helper = TraceCodeHelper()
    
    # 索引範例專案
    example_dir = Path(__file__).parent.parent / "examples" / "user_management_system"
    
    if not example_dir.exists():
        print(f"[ERROR] 找不到範例專案: {example_dir}")
        return
    
    print(f"\n[*] 索引專案: {example_dir.name}")
    success = helper.index_project(str(example_dir))
    
    if not success:
        print("[ERROR] 索引失敗")
        return
    
    # 執行展示
    demo1_natural_language_query(helper)
    demo2_path_tracing(helper)
    demo3_function_analysis(helper)
    demo4_visualization(helper)
    demo5_variable_tracking(helper)
    
    # 總結
    print_header("展示完成")
    print("\n[OK] 成功展示以下功能:")
    print("    1. 自然語言查詢 -> RAG 定位 Entry Point")
    print("    2. AST 解析 -> 建立呼叫圖")
    print("    3. 路徑追蹤 -> 找出函數呼叫鏈")
    print("    4. 視覺化 -> 產生路徑圖")
    print("    5. 變數追蹤 -> Def-Use Chain")
    print("\n[INFO] 這是一個務實、可執行的原型系統")
    print("    - 使用 Python AST 進行靜態分析")
    print("    - 使用 TF-IDF 進行語義檢索（可升級為 Transformer）")
    print("    - 使用 NetworkX 建構呼叫圖")
    print("    - 針對查詢動態產生局部圖，而非全域大圖")
    print("\n[INFO] 輸出檔案位置: output/")
    print("=" * 70)


if __name__ == "__main__":
    main()
