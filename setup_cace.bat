REM Copyright (c) 2026 Rayyan Anwar
@echo off
setlocal
cd /d "%~dp0"
echo ==========================================
echo CACE - CPU-first Compute Analysis Setup
echo ==========================================
where py >nul 2>nul
if errorlevel 1 (
  echo Python Launcher not found. Install Python 3.11 or 3.12 from python.org.
  pause
  exit /b 1
)
if not exist .venv\Scripts\python.exe (
  py -3.12 -m venv .venv >nul 2>nul
  if errorlevel 1 py -3.11 -m venv .venv
)
if not exist .venv\Scripts\python.exe (
  echo Could not create a Python 3.11/3.12 environment.
  echo Check installed versions with: py -0p
  pause
  exit /b 1
)
.venv\Scripts\python.exe -c "import sys; raise SystemExit(0 if sys.version_info[:2] in ((3,11),(3,12)) else 1)"
if errorlevel 1 (
  echo Existing .venv must use Python 3.11 or 3.12.
  echo Delete .venv and run setup again.
  pause
  exit /b 1
)
.venv\Scripts\python.exe -m pip install --upgrade pip
if errorlevel 1 goto :fail
echo Installing CPU-safe base dependencies...
.venv\Scripts\python.exe -m pip install -r requirements-cpu.txt
if errorlevel 1 goto :fail
echo.
echo Optional AI demo and safe .safetensors model loading dependencies:
echo NVIDIA GPU is NOT required. CPU benchmarks work without PyTorch.
echo Activate the venv, then run: python -m pip install -r requirements-ai.txt
echo For NVIDIA CUDA, select a compatible official PyTorch build:
echo https://pytorch.org/get-started/locally/
echo.
echo Setup complete. Run start_cace.bat for the dashboard.
pause
exit /b 0
:fail
echo Dependency installation failed. Check internet access and Python version.
pause
exit /b 1
