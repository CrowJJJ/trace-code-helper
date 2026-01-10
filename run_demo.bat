@echo off
REM 設定為 UTF-8，避免中文顯示亂碼
chcp 65001 > nul
set PYTHONIOENCODING=utf-8
REM 請確保本檔以 UTF-8 (含 BOM) 編碼儲存，以獲得最佳相容性

REM Trace Code Helper - 啟動腳本 (Windows)
REM 自動使用虛擬環境執行 demo.py

echo ============================================================
echo   Trace Code Helper - 完整展示
echo ============================================================
echo.

REM 檢查虛擬環境是否存在
if not exist ".venv\Scripts\python.exe" (
    echo [錯誤] 找不到虛擬環境
    echo.
    echo 請先建立虛擬環境:
    echo   python -m venv .venv
    echo   .venv\Scripts\activate
    echo   pip install networkx matplotlib
    echo.
    pause
    exit /b 1
)

REM 使用虛擬環境的 Python 執行
echo [執行] 使用虛擬環境執行 tests\demo.py...
echo.
.venv\Scripts\python.exe tests\demo.py

echo.
echo ============================================================
echo   執行完成
echo ============================================================
pause
