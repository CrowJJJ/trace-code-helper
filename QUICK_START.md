# 🚀 快速啟動指南

## 執行展示程式

### 方式 1：直接執行（推薦）
```bash
python demo.py
```

### 方式 2：執行變數追蹤測試
```bash
python test_variable_tracking.py
```

---

## 輸出內容

### demo.py 會展示：
1. ✅ 自然語言查詢（3 個範例）
2. ✅ 函數路徑追蹤（2 個範例）
3. ✅ 函數分析（3 個函數）
4. ✅ 視覺化圖片（自動開啟）
5. ✅ 變數追蹤（4 個測試）

### test_variable_tracking.py 會測試：
1. ✅ 列出函數變數
2. ✅ 變數摘要
3. ✅ 單一函數追蹤
4. ✅ 跨函數追蹤
5. ✅ 邊界條件

---

## 預期輸出位置

```
output/
├── trace_使用者登入.png
├── trace_快取機制.png
├── trace_資料庫查詢.png
└── path_authenticate_to_query_db.png
```

---

## 系統需求

- Python 3.8+
- networkx
- matplotlib

### 安裝依賴
```bash
pip install networkx matplotlib
```

---

## 功能展示順序

1. **索引專案** (~0.3 秒)
   - 解析 5 個檔案
   - 找到 43 個函數
   - 建立呼叫圖
   - 建立 RAG 索引
   - 初始化變數追蹤器

2. **自然語言查詢**
   - 「使用者登入流程」
   - 「快取機制」
   - 「資料庫查詢」

3. **路徑追蹤**
   - authenticate → query_db

4. **函數分析**
   - authenticate
   - query_db
   - cache_user_data

5. **視覺化**
   - 自動開啟圖片

6. **變數追蹤** ⭐ NEW
   - 列出函數變數
   - 變數摘要
   - 單一函數追蹤
   - 跨函數追蹤

---

## 常見問題

### Q: 圖片沒有自動開啟？
A: 圖片已儲存在 `output/` 目錄，可手動開啟。

### Q: 出現 ModuleNotFoundError?
A: 執行 `pip install networkx matplotlib`

### Q: 中文顯示亂碼？
A: 程式會自動設定 UTF-8 編碼（Windows CMD）

### Q: 想測試自己的專案？
A: 修改 demo.py 中的 `example_dir` 路徑即可

---

## 進階使用

### 整合到自己的專案
```python
from trace_helper import TraceCodeHelper

# 初始化
helper = TraceCodeHelper()

# 索引專案
helper.index_project("path/to/your/project")

# 自然語言查詢
result = helper.trace_by_query("使用者登入")

# 路徑追蹤
result = helper.trace_path("func_a", "func_b")

# 變數追蹤
result = helper.trace_variable(
    variable="user_id",
    source_func="authenticate",
    target_func="query_db"
)
```

---

## 檔案結構

```
src/
├── ast_analyzer/
│   ├── simple_parser.py
│   ├── call_graph_builder.py
│   └── variable_tracker.py      
├── rag_retriever/
│   └── simple_rag.py
└── trace_helper.py

examples/
└── user_management_system/      (5 個檔案, 43 個函數)

demo.py                          (完整展示)
test_variable_tracking.py        (變數追蹤測試)
```

---

## 效能參考

**測試環境**: Windows 11, Python 3.13

| 操作 | 時間 |
|------|------|
| 專案索引 (43 函數) | ~0.3 秒 |
| 自然語言查詢 | ~0.1 秒 |
| 路徑追蹤 | ~0.05 秒 |
| 變數追蹤 (單一函數) | ~0.01 秒 |
| 變數追蹤 (跨函數) | ~0.05 秒 |
| 視覺化產生 | ~1 秒 |

---

## 支援

- **文檔**: README.md
- **檢查清單**: CHECKLIST.md
- **進度報告**: PROGRESS_REPORT.md
- **變數追蹤報告**: VARIABLE_TRACKING_REPORT.md
- **完成總結**: COMPLETION_SUMMARY.md

---

**準備就緒，開始展示！** 🚀
