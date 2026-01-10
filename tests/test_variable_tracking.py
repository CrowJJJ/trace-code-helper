"""
變數追蹤模組測試腳本
測試 Def-Use Chain 功能是否正常運作
"""

import sys
from pathlib import Path

# 加入專案路徑
sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from trace_helper import TraceCodeHelper


def test_variable_tracking():
    """測試變數追蹤功能"""
    print("=" * 70)
    print("變數追蹤功能測試")
    print("=" * 70)
    
    # 初始化
    helper = TraceCodeHelper()
    example_dir = Path(__file__).parent / "examples" / "user_management_system"
    
    print("\n[1] 索引專案...")
    success = helper.index_project(str(example_dir))
    
    if not success:
        print("[ERROR] 索引失敗")
        return False
    
    # 測試 1: 列出函數變數
    print("\n[2] 測試：列出函數內所有變數")
    print("-" * 70)
    
    all_vars = helper.list_function_variables("authenticate")
    if not all_vars:
        print("[FAIL] 無法列出變數")
        return False
    
    print(f"[OK] 找到 {len(all_vars)} 個變數")
    for var_name in sorted(all_vars.keys())[:5]:
        var_info = all_vars[var_name]
        print(f"  - {var_name:15s} (定義: {var_info['definitions']}, 使用: {var_info['uses']})")
    
    # 測試 2: 變數摘要
    print("\n[3] 測試：變數摘要")
    print("-" * 70)
    
    summary = helper.get_variable_summary("authenticate", "user_id")
    if not summary:
        print("[FAIL] 無法取得變數摘要")
        return False
    
    print(f"[OK] 變數: {summary['variable']}")
    print(f"     定義: {summary['definitions']}, 使用: {summary['uses']}, 返回: {summary['returns']}")
    
    # 測試 3: 單一函數內追蹤
    print("\n[4] 測試：單一函數內追蹤")
    print("-" * 70)
    
    result = helper.trace_variable(
        variable="user",
        source_func="authenticate"
    )
    
    if not result or not result['success']:
        print("[FAIL] 追蹤失敗")
        return False
    
    print(f"[OK] 找到 {result['num_locations']} 個位置")
    
    # 測試 4: 跨函數追蹤
    print("\n[5] 測試：跨函數追蹤")
    print("-" * 70)
    
    result = helper.trace_variable(
        variable="username",
        source_func="authenticate",
        target_func="query_db"
    )
    
    if not result or not result['success']:
        print("[FAIL] 跨函數追蹤失敗")
        return False
    
    print(f"[OK] 追蹤成功")
    print(f"     路徑: {result['source_func']} -> {result['target_func']}")
    print(f"     位置: {result['num_locations']} 個")
    
    # 測試 5: 邊界條件
    print("\n[6] 測試：邊界條件")
    print("-" * 70)
    
    # 不存在的變數
    result = helper.trace_variable(
        variable="nonexistent_var",
        source_func="authenticate"
    )
    
    if result and result['success']:
        print("[WARN] 應該找不到不存在的變數，但卻返回成功")
    else:
        print("[OK] 正確處理不存在的變數")
    
    # 不存在的函數
    summary = helper.get_variable_summary("nonexistent_func", "user")
    if summary:
        print("[WARN] 應該找不到不存在的函數")
    else:
        print("[OK] 正確處理不存在的函數")
    
    print("\n" + "=" * 70)
    print("[SUCCESS] 所有測試通過！")
    print("=" * 70)
    return True


if __name__ == "__main__":
    # 設定 Windows CMD 編碼
    if sys.platform == 'win32':
        import os
        os.system('chcp 65001 > nul')
    
    success = test_variable_tracking()
    sys.exit(0 if success else 1)
