# Trace Code Helper - Startup Script (PowerShell)

Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "  Trace Code Helper - Demo" -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host ""

# Check if virtual environment exists
if (-not (Test-Path ".venv\Scripts\python.exe")) {
    Write-Host "[Error] Virtual environment not found" -ForegroundColor Red
    Write-Host ""
    Write-Host "Please create virtual environment first:"
    Write-Host "  python -m venv .venv"
    Write-Host "  .venv\Scripts\activate"
    Write-Host "  pip install networkx matplotlib"
    Write-Host ""
    Read-Host "Press Enter to exit"
    exit 1
}

# Run using virtual environment Python
Write-Host "[Running] Executing demo.py with virtual environment..." -ForegroundColor Green
Write-Host ""
& .venv\Scripts\python.exe tests\demo.py

Write-Host ""
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "  Completed" -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan
Read-Host "Press Enter to exit"
