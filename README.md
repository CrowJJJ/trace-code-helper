# 🔍 Trace Code Helper

> **Intent-Driven Code Tracing Assistant**  
> 結合 RAG（語義檢索）與 AST（靜態分析）的混合架構，將自然語言查詢轉換為精準的程式碼追蹤地圖

[![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)](https://python.org)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Status](https://img.shields.io/badge/Status-POC%20Ready-brightgreen.svg)](MEETING_READY_REPORT.md)

---

## 🎯 解決的問題

傳統程式碼追蹤工具的痛點：
- **聽不懂意圖**：只能用函數名搜尋，產生大量無關結果
- **資訊過載**：畫出整個系統的呼叫圖，成為無法理解的大雜燴

**我們的解決方案**：
```
自然語言查詢 → RAG語義檢索 → AST精準分析 → 局部視覺化
```

## ✨ 核心功能

### 🔍 自然語言查詢
```python
helper.trace_by_query(query="使用者登入流程")
# 自動找到: authenticate(), validate_credentials(), is_account_active()
```

### 🔬 變數追蹤 (Def-Use Chain) ⭐ 
```python
helper.trace_variable(variable="user_id", source_func="authenticate")
# 追蹤: DEF(29行) → USE(32行) → USE(35行) → RETURN(35行)
```

### 🌲 路徑追蹤
```python
helper.trace_path(source="authenticate", target="query_db")
# 發現: authenticate → is_account_active → query_db
```

### 📊 專業視覺化
- 🎨 **無亂碼**: 英文標籤 + Monospace 字體
- 🎯 **局部圖**: 針對查詢動態產生，避免全域大雜燴
- 🌈 **多層次**: 函數呼叫圖 + 變數追蹤圖

## 🚀 快速開始

### 1. 安裝依賴
```bash
git clone https://github.com/CrowJJJ/trace-code-helper.git
cd trace-code-helper
python -m venv .venv
.venv\Scripts\activate  # Windows
pip install -r requirements.txt
```

### 2. 執行展示
```bash
# Windows - 一鍵執行
.\run_demo.bat

# 或直接執行
python tests\demo.py
```

### 3. 查看結果
展示會自動產生視覺化圖片在 `output/` 目錄：
- `trace_使用者登入流程.png` - 登入流程追蹤圖
- `var_user_in_authenticate.png` - 變數追蹤圖  
- `path_authenticate_to_query_db.png` - 路徑追蹤圖

## 🏗️ 技術架構

```mermaid
graph TD
    A[自然語言查詢] --> B[TF-IDF 語義檢索]
    B --> C[RAG Entry Point 定位]
    C --> D[Python AST 解析]
    D --> E[NetworkX 呼叫圖]
    E --> F[變數追蹤分析]
    F --> G[Matplotlib 視覺化]
    G --> H[PNG 圖片輸出]
```

### 技術選型
- **🐍 Python AST**: 原生靜態分析，穩定可靠
- **🕸️ NetworkX**: 圖結構建構與演算法  
- **🔍 TF-IDF**: 語義檢索（可升級為 Transformer）
- **📊 Matplotlib**: 專業視覺化輸出
- **🎯 混合架構**: RAG + AST 創新結合

## 📁 專案結構

```
trace-code-helper/
├── src/                    # 核心程式碼
│   ├── trace_helper.py     # 主要API
│   ├── rag_search/         # RAG檢索引擎
│   ├── ast_analyzer/       # AST分析器
│   └── visualizer/         # 視覺化工具
├── tests/                  # 測試與展示
│   ├── demo.py            # 完整展示腳本 ⭐
│   └── verify_no_garbled.py
├── examples/               # 範例專案
│   └── user_management_system/
├── output/                 # 視覺化圖片
└── docs/                   # 技術文檔
```

## 範例輸出與視覺化

以下示例顯示系統產生的典型追蹤結果與對應圖片（位於 `output/`）：

### 使用者登入流程（示例）
- 說明：以自然語言查詢為入口，系統會自動定位 Entry Point 並產生局部呼叫圖與資料流視覺化（包含變數追蹤）。

程式碼範例：
```python
# 使用自然語言查詢並產生視覺化圖片
result = helper.trace_by_query(
    query="使用者登入流程",
    show_visualization=True
)
```

圖片預覽：

![trace_使用者登入流程](./output/trace_使用者登入流程.png)
*`output/trace_使用者登入流程.png` — 登入流程的局部呼叫圖與資料流示意。*

---


### 單一函數追蹤（範例）
- 路徑摘要：DEF → USE → USE

程式碼範例：
```python
# 在 authenticate() 內追蹤變數 'user'
result = helper.trace_variable(
    variable="user",
    source_func="authenticate",
    show_visualization=True
)
```

圖片預覽：

![var_user_in_authenticate](./output/var_user_in_authenticate.png)
*`output/var_user_in_authenticate.png` — 顯示 `authenticate` 函數內的 Def‑Use 流向。*

---

### 跨函數變數追蹤（範例）
- 說明：追蹤變數在不同函數之間的傳遞路徑，並同時展示呼叫鏈與資料流。

程式碼範例：
```python
# 追蹤 username 從 authenticate 流向 query_db，並產生視覺化圖
result = helper.trace_variable(
    variable="username",
    source_func="authenticate",
    target_func="query_db",
    show_visualization=True
)
```

圖片預覽：

![var_username_authenticate_to_query_db](./output/var_username_authenticate_to_query_db.png)
*`output/var_username_authenticate_to_query_db.png` — 顯示跨函數的 Def‑Use Chain 與相關呼叫路徑。*

---

### 視覺化特色
- ✅ 無亂碼：所有標籤採用英文（PARAM / DEF / USE / RETURN），搭配等寬字型顯示。  
- ✅ 高可讀性：色彩區分不同類型節點（參數、定義、使用、回傳）。  
- ✅ 函數結構清晰：每個函數以框架分隔，箭頭呈現函數間呼叫與資料流向。  
- ✅ 自動化輸出：執行時自動將 PNG 存於 `output/`，方便展示與匯出。

---

## 🚀 快速開始

### 方法 1: 使用啟動腳本（最簡單）

**Windows (命令提示字元):**
```bash
run_demo.bat
```

**Windows (PowerShell):**
```powershell
.\run_demo.ps1
```

腳本會自動檢查虛擬環境並執行展示。

### 方法 2: 手動安裝與執行

#### 安裝依賴
```bash
# 建立虛擬環境（建議）
python -m venv .venv

# 啟動虛擬環境
.venv\Scripts\activate  # Windows
source .venv/bin/activate  # Linux/Mac

# 安裝套件
pip install networkx matplotlib
```

#### 執行展示
```bash
python tests/demo.py
```

### 方法 3: 直接使用虛擬環境的 Python
```bash
.venv\Scripts\python.exe tests/demo.py  # Windows
.venv/bin/python tests/demo.py  # Linux/Mac
```

展示會自動：
1. 索引範例專案 (`examples/user_management_system`)
2. 執行自然語言查詢
3. 追蹤函數呼叫路徑
4. 產生視覺化圖片至 `output/`

---

## 📁 專案結構

```
Trace-Code-Helper/
├── README.md              # 專案主要說明
├── QUICK_START.md         # 快速開始指南
├── requirements_full.txt  # 完整依賴清單
├── run_demo.bat/.ps1      # 一鍵執行腳本
│
├── src/                   # 核心程式碼
│   ├── ast_analyzer/      # AST 解析與呼叫圖
│   │   ├── simple_parser.py
│   │   ├── call_graph_builder.py
│   │   └── variable_tracker.py
│   ├── rag_retriever/     # RAG 語義檢索
│   │   └── simple_rag.py
│   └── trace_helper.py    # 核心整合模組
│
├── tests/                 # 測試與展示
│   ├── demo.py           # 完整展示腳本 ⭐
│   ├── test_variable_tracking.py
│   └── verify_no_garbled.py
│
├── examples/              # 測試用範例專案
│   └── user_management_system/
│
├── output/                # 視覺化輸出
│   └── *.png             # 自動生成的圖片
│
└── docs/                  # 詳細文檔
    ├── POC_COMPLETE_REPORT.md     # ⭐ POC 完整報告
    ├── LITERATURE_REVIEW.md      # 📚 文獻探討
    ├── TECH_STACK_ANALYSIS.md    # 🔧 技術盤點
    └── MEETING_GUIDE.md          # 🎤 Meeting 展示指南
```

---

## 🛠️ 技術架構

```
自然語言查詢: "追蹤 user_id 在登入流程中的傳遞"
                    ↓
        ┌───────────────────────┐
        │  RAG 檢索引擎         │
        │  (TF-IDF 語義匹配)    │
        └───────────────────────┘
                    ↓
        Entry Point: authenticate()
                    ↓
        ┌───────────────────────┐
        │  AST 解析器           │
        │  (提取呼叫關係)        │
        └───────────────────────┘
                    ↓
        ┌───────────────────────┐
        │  Call Graph 建構器    │
        │  (NetworkX 圖分析)    │
        └───────────────────────┘
                    ↓
        局部呼叫圖 + 視覺化
```

**技術棧：**
- **RAG**: TF-IDF (可升級為 CodeBERT/OpenAI)
- **AST**: Python `ast` 模組
- **Graph**: NetworkX
- **視覺化**: Matplotlib

---

## 🎓 使用案例

### 理解「登入流程」
```python
result = helper.trace_by_query(query="使用者登入")
# 輸出: Entry Points + 相關函數 + 視覺化圖
```

### 追蹤函數路徑
```python
result = helper.trace_path(source="authenticate", target="query_db")
# 輸出: authenticate → is_account_active → query_db
```

### 變數追蹤
```python
# 列出函數內所有變數
all_vars = helper.list_function_variables("authenticate")
# 找到: username, password, user, user_id 等 7 個變數

# 變數詳細摘要
summary = helper.get_variable_summary("authenticate", "user_id")
# 定義次數: 1, 使用次數: 3, 返回次數: 1

# 單一函數內追蹤
result = helper.trace_variable(
    variable="user",
    source_func="authenticate"
)
# 輸出: DEF → USE → USE

# 跨函數追蹤
result = helper.trace_variable(
    variable="username",
    source_func="authenticate",
    target_func="query_db"
)
# 追蹤變數如何從 authenticate 流向 query_db
```

---

## 📝 待開發功能

- [x] 變數追蹤（Def-Use Chain）✅ 已完成
- [ ] 型別推斷
- [ ] 升級 RAG（Sentence Transformers）
- [ ] 支援更多語言（JS/TS/Java）
- [ ] Web UI
- [ ] 文獻探討
- [ ] Meeting 簡報

---

## 💡 核心貢獻

1. **務實可行**：基於成熟的 Python 生態系
2. **意圖導向**：RAG 理解自然語言查詢
3. **動態圖生成**：針對查詢產生局部圖
4. **無幻覺**：靜態分析確保精準

---

## 📚 詳細文檔

- 📖 [技術盤點](docs/TECH_STACK_ANALYSIS.md) - 深度技術分析
- 📝 [文獻探討](docs/LITERATURE_REVIEW.md) - 學術研究背景  
- 🎤 [展示指南](docs/MEETING_GUIDE.md) - Meeting展示腳本
- 📊 [完整報告](docs/POC_COMPLETE_REPORT.md) - POC專案報告
- ✅ [就緒報告](MEETING_READY_REPORT.md) - 測試完成狀態

## 🧪 測試與驗證

```bash
# 執行完整展示
python tests\demo.py

# 驗證視覺化無亂碼  
python tests\verify_no_garbled.py
```

### 測試覆蓋
- ✅ 自然語言查詢：3種查詢類型
- ✅ 路徑追蹤：函數間呼叫路徑
- ✅ 變數追蹤：單函數 + 跨函數追蹤
- ✅ 視覺化：8個PNG圖片，無亂碼
- ✅ 效能：43個函數，<30秒完整分析

## 🎯 使用案例

### Legacy Code 理解
```python
# 情境：接手老舊專案，想了解登入機制
helper.trace_by_query("使用者登入驗證流程")
# → 自動找到: authenticate() → validate_credentials() → query_db()
```

### 程式碼重構
```python
# 情境：重構前想了解變數如何流動
helper.trace_variable("user_id", "authenticate", "update_profile")  
# → 視覺化顯示變數在函數間的傳遞路徑
```

### 除錯協助
```python
# 情境：追蹤特定功能的執行路徑
helper.trace_path("login_endpoint", "database_query")
# → 找出最短呼叫路徑，協助定位問題
```
---

## 🚀 Git 工作流與 Commit 命名規範（簡短）

本專案遵循 GitHub Flow 與 Angular Conventional Commits。完整規範與範例請參考：

- [docs/GIT_FLOW_COMMIT_GUIDELINES.md](./docs/GIT_FLOW_COMMIT_GUIDELINES.md)


## 📄 授權

本專案採用 [MIT License](LICENSE) 授權。

---

**⭐ 如果這個專案對你有幫助，請給個星星支持！**

