REM Copyright (c) 2026 Rayyan Anwar
@echo off
echo CACE GPU / CUDA diagnostics
where nvidia-smi >nul 2>nul
if errorlevel 1 (echo nvidia-smi not found - NVIDIA driver/GPU telemetry unavailable.) else (nvidia-smi)
if exist .venv\Scripts\python.exe (
  .venv\Scripts\python.exe -c "from core.hardware import detect_hardware; print(detect_hardware())"
) else (
  py -3.11 -c "import sys; sys.path.insert(0,'.'); from core.hardware import detect_hardware; print(detect_hardware())"
)
pause
