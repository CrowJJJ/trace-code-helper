"""
驗證變數追蹤視覺化圖片無亂碼
"""

import sys
from pathlib import Path

# 加入 src 路徑
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from trace_helper import TraceCodeHelper

print("=" * 70)
print("  驗證變數追蹤視覺化無亂碼測試")
print("=" * 70)

# 初始化
print("\n[*] 初始化系統...")
helper = TraceCodeHelper()
example_dir = Path(__file__).parent.parent / "examples" / "user_management_system"
helper.index_project(str(example_dir))
print("    [OK] 系統初始化完成")

# 測試 1: 單一函數內的變數追蹤
print("\n" + "=" * 70)
print("[TEST 1] 單一函數內的變數追蹤視覺化")
print("=" * 70)
print("[*] 追蹤變數 'user' 在 'authenticate' 函數中")

result1 = helper.trace_variable(
    variable="user",
    source_func="authenticate",
    show_visualization=True
)

if result1.get('success'):
    print(f"    [OK] 追蹤成功，找到 {result1['num_locations']} 個位置")
    if result1.get('graph_file'):
        print(f"    [INFO] 圖片已產生: {result1['graph_file']}")
    print("    [CHECK] 請檢查圖片中的標籤:")
    print("            - PARAM (Parameter) - 淺橙色")
    print("            - DEF (Define) - 淺藍色")
    print("            - USE (Usage) - 淺綠色")
    print("            - RETURN (Return value) - 淺粉色")
    print("            - 所有文字應使用等寬字體 (monospace)")
    print("            - 不應出現亂碼或中文標籤")
else:
    print("    [ERROR] 追蹤失敗")

# 測試 2: 跨函數變數追蹤
print("\n" + "=" * 70)
print("[TEST 2] 跨函數變數追蹤視覺化")
print("=" * 70)
print("[*] 追蹤變數 'username' 從 'authenticate' 到 'query_db'")

result2 = helper.trace_variable(
    variable="username",
    source_func="authenticate",
    target_func="query_db",
    show_visualization=True
)

if result2.get('success'):
    print(f"    [OK] 跨函數追蹤成功")
    print(f"    [INFO] 追蹤路徑: {result2['source_func']} -> ... -> {result2['target_func']}")
    print(f"    [INFO] 找到 {result2['num_locations']} 個位置")
    if result2.get('graph_file'):
        print(f"    [INFO] 圖片已產生: {result2['graph_file']}")
    print("    [CHECK] 請檢查圖片中:")
    print("            - 函數框架清楚分隔")
    print("            - 變數流向箭頭明確")
    print("            - 所有標籤為英文")
    print("            - 無中文亂碼")
else:
    print("    [ERROR] 追蹤失敗")

# 測試 3: 另一個變數的追蹤
print("\n" + "=" * 70)
print("[TEST 3] 另一個變數的追蹤視覺化")
print("=" * 70)
print("[*] 追蹤變數 'user_id' 在 'authenticate' 函數中")

result3 = helper.trace_variable(
    variable="user_id",
    source_func="authenticate",
    show_visualization=True
)

if result3.get('success'):
    print(f"    [OK] 追蹤成功，找到 {result3['num_locations']} 個位置")
    if result3.get('graph_file'):
        print(f"    [INFO] 圖片已產生: {result3['graph_file']}")
    for i, loc in enumerate(result3['trace_path'], 1):
        print(f"        {i}. [{loc['type'].upper():6s}] Line {loc['line']:3d} - {loc['context'][:50]}")
else:
    print("    [ERROR] 追蹤失敗")

# 總結
print("\n" + "=" * 70)
print("  驗證總結")
print("=" * 70)
print("[*] 已產生以下變數追蹤視覺化圖片:")
output_dir = Path("output")
var_images = sorted(output_dir.glob("var_*.png"))
for i, img in enumerate(var_images, 1):
    size_kb = img.stat().st_size / 1024
    print(f"    {i}. {img.name:50s} ({size_kb:.1f} KB)")

print("\n[CHECK] 視覺化圖片檢查清單:")
print("    ✓ 所有標籤使用英文 (PARAM, DEF, USE, RETURN)")
print("    ✓ 所有文字使用等寬字體 (monospace)")
print("    ✓ 不同類型使用不同顏色區分")
print("    ✓ 函數框架清楚分隔")
print("    ✓ 行號與程式碼上下文清楚顯示")
print("    ✓ 無中文亂碼")
print("\n[*] 請開啟圖片確認以上項目")
print("=" * 70)
