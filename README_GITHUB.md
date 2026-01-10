# 🔍 Trace Code Helper

> **Intent-Driven Code Tracing Assistant**  
> 結合 RAG（語義檢索）與 AST（靜態分析）的混合架構，將自然語言查詢轉換為精準的程式碼追蹤地圖

[![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)](https://python.org)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Status](https://img.shields.io/badge/Status-POC%20Ready-brightgreen.svg)](docs/MEETING_READY_REPORT.md)

---

## 🎯 專案願景

傳統的程式碼追蹤工具存在兩大痛點：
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

### 🌲 路徑追蹤
```python
helper.trace_path(source="authenticate", target="query_db")
# 發現: authenticate → is_account_active → query_db
```

### 🔬 變數追蹤 (Def-Use Chain) ⭐
```python
helper.trace_variable(variable="user_id", source_func="authenticate")
# 追蹤: DEF(29行) → USE(32行) → USE(35行) → RETURN(35行)
```

### 📊 視覺化輸出
- 🎨 **無亂碼**: 英文標籤 + Monospace 字體
- 🎯 **局部圖**: 針對查詢動態產生，避免全域大雜燴  
- 🌈 **多層次**: 函數呼叫圖 + 變數追蹤圖

## 🚀 快速開始

### 1. 安裝依賴
```bash
git clone https://github.com/your-username/trace-code-helper.git
cd trace-code-helper
python -m venv .venv
.venv\Scripts\activate  # Windows
# source .venv/bin/activate  # macOS/Linux
pip install -r requirements_full.txt
```

### 2. 執行展示
```bash
# Windows
.\run_demo.bat

# PowerShell
.\run_demo.ps1

# 直接執行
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
│   ├── demo.py            # 完整展示腳本
│   └── verify_no_garbled.py
├── examples/               # 範例專案
│   └── user_management_system/
├── docs/                   # 文檔
│   ├── TECH_STACK_ANALYSIS.md
│   ├── LITERATURE_REVIEW.md
│   └── MEETING_GUIDE.md
├── output/                 # 輸出圖片
└── requirements_full.txt   # 依賴清單
```

## 📚 詳細文檔

- 📖 [技術盤點](docs/TECH_STACK_ANALYSIS.md) - 深度技術分析
- 📝 [文獻探討](docs/LITERATURE_REVIEW.md) - 學術研究背景
- 🎤 [展示指南](docs/MEETING_GUIDE.md) - Meeting展示腳本
- 📊 [完整報告](docs/POC_COMPLETE_REPORT.md) - POC專案報告
- ✅ [就緒報告](docs/MEETING_READY_REPORT.md) - 測試完成狀態

## 🎨 展示截圖

![自然語言查詢](docs/images/trace_query_example.png)
*自然語言查詢：「使用者登入流程」自動找到相關函數*

![變數追蹤](docs/images/variable_trace_example.png)
*變數追蹤：Def-Use Chain 視覺化，無中文亂碼*

![路徑追蹤](docs/images/path_trace_example.png)
*路徑追蹤：函數間呼叫關係清楚標示*

## 🧪 測試與驗證

```bash
# 執行完整測試
python tests\demo.py

# 驗證視覺化無亂碼
python tests\verify_no_garbled.py

# 單獨測試變數追蹤
python tests\test_var_viz.py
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

## 🤝 貢獻指南

1. Fork 本專案
2. 建立功能分支 (`git checkout -b feature/amazing-feature`)
3. 提交變更 (`git commit -m 'Add amazing feature'`)
4. 推送分支 (`git push origin feature/amazing-feature`)
5. 開啟 Pull Request

## 📋 Todo & 未來規劃

- [ ] 支援更多語言（Java, C++, JavaScript）
- [ ] 整合 Transformer 模型（BERT/CodeBERT）
- [ ] Web UI 介面
- [ ] IDE 外掛（VS Code Extension）
- [ ] 效能最佳化（大型專案支援）
- [ ] CI/CD 整合

## 📄 授權

本專案採用 [MIT License](LICENSE) 授權。

## 👨‍💻 作者

**Your Name** - *Initial work*

## 🙏 致謝

- Python AST 社群
- NetworkX 開發團隊  
- scikit-learn 貢獻者
- 所有提供範例程式碼的開發者

---

**⭐ 如果這個專案對你有幫助，請給個星星支持！**
