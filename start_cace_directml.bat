@echo off
setlocal
cd /d "%~dp0"

py -3.11 --version >nul 2>&1
if errorlevel 1 (
    echo CACE DirectML requires Python 3.11 and the Windows Python Launcher.
    echo Install Python 3.11, then run this file again.
    pause
    exit /b 1
)

if not exist ".venv-directml\Scripts\python.exe" (
    echo Creating the optional DirectML environment...
    py -3.11 -m venv .venv-directml
    if errorlevel 1 goto failed
)

call ".venv-directml\Scripts\activate.bat"
python -c "import streamlit, torch_directml, safetensors" >nul 2>&1
if errorlevel 1 (
    echo Installing CACE DirectML dependencies. This may take several minutes...
    python -m pip install --upgrade pip
    if errorlevel 1 goto failed
    python -m pip install -r requirements-directml.txt
    if errorlevel 1 goto failed
)

echo Starting CACE with optional DirectML GPU support...
python -m streamlit run dashboard\ui.py
goto end

:failed
echo.
echo DirectML setup failed. Check the error above and confirm Python 3.11 and a compatible Windows GPU driver are installed.
pause
exit /b 1

:end
endlocal
