@echo off
REM Copyright (c) 2026 Rayyan Anwar
setlocal EnableExtensions
cd /d "%~dp0"
title CACE - One-click Dashboard Launcher

echo ==========================================
echo   CACE - Compute Analysis ^& Evaluation
echo   One-click local dashboard
echo ==========================================
echo.

if not exist ".venv\Scripts\python.exe" (
    echo [1/3] Creating the local Python environment...
    where py >nul 2>nul
    if errorlevel 1 (
        echo Python Launcher was not found.
        echo Install Python 3.11 or 3.12 and enable the Python Launcher.
        goto :fail
    )
    py -3.12 -m venv .venv >nul 2>nul
    if errorlevel 1 py -3.11 -m venv .venv
    if errorlevel 1 (
        echo Could not create a Python 3.11/3.12 environment.
        echo Check that Python 3.11 or 3.12 is installed: py -0p
        goto :fail
    )
)

set "PYTHON_EXE=%CD%\.venv\Scripts\python.exe"
"%PYTHON_EXE%" -c "import sys; raise SystemExit(0 if sys.version_info[:2] in ((3,11),(3,12)) else 1)"
if errorlevel 1 (
    echo The existing .venv is not Python 3.11 or 3.12.
    echo Delete the .venv folder and launch this file again.
    goto :fail
)

"%PYTHON_EXE%" -c "import streamlit, psutil, numpy, pandas, plotly" >nul 2>nul
if errorlevel 1 (
    echo [2/3] Installing CACE CPU dependencies. This happens only when needed...
    "%PYTHON_EXE%" -m pip install --upgrade pip
    if errorlevel 1 goto :fail
    "%PYTHON_EXE%" -m pip install -r requirements-cpu.txt
    if errorlevel 1 goto :fail
) else (
    echo [2/3] Dependencies already installed. Skipping setup.
)

echo.
echo [3/3] Starting CACE dashboard...
echo Keep this window open while using CACE.
echo Close this window to stop the local dashboard.
echo.
"%PYTHON_EXE%" -m streamlit run app.py --server.headless true
if errorlevel 1 (
    echo.
    echo CACE stopped with an error. Review the message above.
    pause
)
exit /b 0

:fail
echo.
echo Setup could not complete. No GPU or NVIDIA CUDA installation is required for CPU mode.
pause
exit /b 1
