REM Copyright (c) 2026 Rayyan Anwar
@echo off
setlocal
cd /d "%~dp0"
echo ==========================================
echo CACE - CPU-first Compute Analysis Setup
echo ==========================================
where py >nul 2>nul
if errorlevel 1 (
  echo Python launcher not found. Install Python 3.11+ from python.org and enable PATH.
  pause
  exit /b 1
)
py -3 -c "import sys; raise SystemExit(0 if sys.version_info >= (3,11) else 1)" >nul 2>nul
if errorlevel 1 (
  echo Python 3.11+ not found. Install Python 3.11 or newer, then rerun.
  pause
  exit /b 1
)
if not exist .venv py -3 -m venv .venv
call .venv\Scripts\activate.bat
python -m pip install --upgrade pip
echo Installing CPU-safe base dependencies...
pip install -r requirements-cpu.txt
echo.
echo Optional PyTorch install for the local AI demo:
echo NVIDIA GPU is NOT required. CPU benchmarks work without PyTorch.\necho Optional CPU-only PyTorch: pip install torch --index-url https://download.pytorch.org/whl/cpu
echo For NVIDIA CUDA, use the current official PyTorch selector:
echo https://pytorch.org/get-started/locally/
echo Select Windows / Pip / Python / a CUDA build supported by your NVIDIA driver.
echo Do not install the CUDA Toolkit unless compiling custom CUDA C++ extensions.
echo.
echo Setup complete. Run run_cace.bat
pause
