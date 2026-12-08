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
REM Use the launcher's selected default Python. This also supports newer versions
REM such as Python 3.13 when the legacy "py -3" selector resolves elsewhere.
py -c "import sys; raise SystemExit(0 if sys.version_info >= (3,11) else 1)" >nul 2>nul
if errorlevel 1 (
  echo Python 3.11+ not found by the Python launcher.
  echo Run "py -0p" to list installed interpreters and set the preferred version.
  pause
  exit /b 1
)
if not exist .venv py -m venv .venv
if errorlevel 1 (
  echo Could not create the virtual environment.
  pause
  exit /b 1
)
call .venv\Scripts\activate.bat
python -m pip install --upgrade pip
if errorlevel 1 exit /b 1
echo Installing CPU-safe base dependencies...
python -m pip install -r requirements-cpu.txt
if errorlevel 1 (
  echo Dependency installation failed. Check your internet connection and Python version.
  pause
  exit /b 1
)
echo.
echo Optional AI demo and safe .safetensors model loading dependencies:
echo NVIDIA GPU is NOT required. CPU benchmarks work without PyTorch.
echo Activate the venv, then run: python -m pip install -r requirements-ai.txt
echo requirements-ai.txt uses the default PyTorch wheel. For NVIDIA CUDA, select a matching official PyTorch build instead:
echo https://pytorch.org/get-started/locally/
echo Select Windows / Pip / Python / a CUDA build supported by your NVIDIA driver.
echo Do not install the CUDA Toolkit unless compiling custom CUDA C++ extensions.
echo.
echo Setup complete. Run run_cace.bat
pause
