REM Copyright (c) 2026 Rayyan Anwar
@echo off
setlocal
cd /d "%~dp0"
if not exist .venv\Scripts\activate.bat (
  echo Environment missing. Run setup_cace.bat first.
  pause
  exit /b 1
)
call .venv\Scripts\activate.bat
python -m streamlit run app.py
