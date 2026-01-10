"""
快速測試變數追蹤視覺化
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))

from trace_helper import TraceCodeHelper

# 設定 UTF-8
if sys.platform == 'win32':
    import os
    os.system('chcp 65001 > nul')

print("=" * 70)
print("Test Variable Tracking Visualization")
print("=" * 70)

# 初始化
helper = TraceCodeHelper()
example_dir = Path(__file__).parent / "examples" / "user_management_system"

print("\n[1] Indexing project...")
helper.index_project(str(example_dir))

print("\n[2] Test 1: Single function variable trace")
print("-" * 70)
result = helper.trace_variable(
    variable="user",
    source_func="authenticate",
    show_visualization=True
)

if result.get('graph_file'):
    print(f"\n[OK] Graph saved: {result['graph_file']}")
else:
    print("\n[WARN] No graph generated")

print("\n[3] Test 2: Cross-function variable trace")
print("-" * 70)
result = helper.trace_variable(
    variable="username",
    source_func="authenticate",
    target_func="query_db",
    show_visualization=True
)

if result.get('graph_file'):
    print(f"\n[OK] Graph saved: {result['graph_file']}")
    
    # 自動開啟圖片
    try:
        import os
        os.startfile(result['graph_file'])
        print("[OK] Graph opened")
    except:
        print("[INFO] Please open graph manually")
else:
    print("\n[WARN] No graph generated")

print("\n" + "=" * 70)
print("[OK] Test completed!")
print("=" * 70)
