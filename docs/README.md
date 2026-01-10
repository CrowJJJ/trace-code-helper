# Trace Code Helper - 文檔導覽

本目錄包含專案的詳細技術文檔與說明。

---

## 📚 主要文檔

### 1. [POC_COMPLETE_REPORT.md](./POC_COMPLETE_REPORT.md) ⭐
**POC 完整報告** - 最重要的文檔
- 專案概述與願景
- 所有完成功能說明  
- 測試結果與效能數據
- 技術架構與創新亮點
- Meeting 展示摘要

### 2. [LITERATURE_REVIEW.md](./LITERATURE_REVIEW.md) 📚
**文獻探討** - 學術基礎
- 語義程式碼搜尋現況
- 程式切片技術限制
- 研究缺口與貢獻
- 相關工作比較

### 3. [TECH_STACK_ANALYSIS.md](./TECH_STACK_ANALYSIS.md) 🔧
**技術盤點** - 選型分析
- Python 生態系工具比較
- 技術選型理由與可行性
- 實作驗證與效能數據
- 與其他方案的比較

### 4. [MEETING_GUIDE.md](./MEETING_GUIDE.md) 🎤
**Meeting 展示指南**
- 15 分鐘展示流程
- Demo 腳本詳細版
- Q&A 準備
- 數據與指標準備

### 5. [VISUALIZATION_GUIDE.md](./VISUALIZATION_GUIDE.md) 🎨
**視覺化指南**
- 所有視覺化功能說明
- 圖片類型與格式
- 彩色編碼規則
- 無亂碼解決方案

### 6. [system_flow_diagrams.md](./system_flow_diagrams.md) 📊
**系統流程圖**
- 系統架構圖
- 資料流程圖
- 模組關係圖

---

## 📖 快速導覽

### 我想了解...

#### 專案整體概況
→ 閱讀 [POC_COMPLETE_REPORT.md](./POC_COMPLETE_REPORT.md)

#### 學術背景與文獻
→ 閱讀 [LITERATURE_REVIEW.md](./LITERATURE_REVIEW.md)

#### 技術選型與工具
→ 閱讀 [TECH_STACK_ANALYSIS.md](./TECH_STACK_ANALYSIS.md)

#### 如何進行 Meeting 展示
→ 閱讀 [MEETING_GUIDE.md](./MEETING_GUIDE.md)

#### 視覺化功能使用
→ 閱讀 [VISUALIZATION_GUIDE.md](./VISUALIZATION_GUIDE.md)

#### 系統架構設計
→ 閱讀 [system_flow_diagrams.md](./system_flow_diagrams.md)

---

## 🗂️ 文檔結構

```
docs/
├── README.md                      # 本文件 - 文檔導覽
├── POC_COMPLETE_REPORT.md        # ⭐ POC 完整報告
├── LITERATURE_REVIEW.md          # 📚 文獻探討
├── TECH_STACK_ANALYSIS.md        # 🔧 技術盤點
├── MEETING_GUIDE.md              # 🎤 Meeting 展示指南
├── system_flow_diagrams.md       # 📊 系統流程圖
```

---

## 📝 文檔維護

### 更新頻率
- **POC_COMPLETE_REPORT.md**: 每次重大功能完成後更新
- **VISUALIZATION_GUIDE.md**: 新增視覺化功能時更新
- **VARIABLE_TRACKING.md**: 變數追蹤功能更新時同步
- **MEETING_GUIDE.md**: Meeting 前 1-2 天最終確認

### 文檔版本
- **當前版本**: v1.0
- **最後更新**: 2026/01/10
- **下次更新**: Meeting 後 (2026/01/17)

---

## 🎯 文檔使用建議

### 準備 Meeting 前
1. 閱讀 **POC_COMPLETE_REPORT.md** 了解整體
2. 閱讀 **MEETING_GUIDE.md** 準備展示
3. 執行 `python tests/demo.py` 確認功能
4. 檢查 `output/` 目錄的圖片

### 開發新功能時
1. 參考 **system_flow_diagrams.md** 了解架構
2. 參考相關模組的技術文檔
3. 更新對應的文檔

### 疑難排解
1. 檢查 **VISUALIZATION_GUIDE.md** 視覺化問題
2. 檢查 **VARIABLE_TRACKING.md** 變數追蹤問題
3. 參考測試腳本 `tests/*.py`

---

## 💡 補充資源

### 根目錄文檔
- `../README.md` - 專案主要說明
- `../QUICK_START.md` - 快速開始指南

### 測試腳本
- `../tests/demo.py` - 完整展示
- `../tests/test_variable_tracking.py` - 變數追蹤測試
- `../tests/verify_no_garbled.py` - 視覺化驗證

### 範例專案
- `../examples/user_management_system/` - 測試用範例

---

**如有疑問，請先查閱 POC_COMPLETE_REPORT.md**

最後更新: 2026/01/10
