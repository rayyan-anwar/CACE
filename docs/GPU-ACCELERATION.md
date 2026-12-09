# Copyright (c) 2026 Rayyan Anwar
# CACE GPU acceleration

CACE keeps CPU mode as the reliable baseline. GPU adapter detection, GPU compute availability and GPU telemetry are separate capabilities.

## Available GPU paths

- **NVIDIA CUDA:** isolated matrix/vector benchmarks and supported PyTorch inference, when compatible NVIDIA drivers and CUDA-enabled PyTorch are installed.
- **Windows DirectML:** optional PyTorch inference acceleration for compatible AMD, Intel or NVIDIA graphics adapters. CACE verifies the backend by allocating a real tensor on the DirectML device. DirectML also runs isolated matrix/vector benchmarks through a dedicated worker process.
- **Browser WebGPU:** browser-based GPU vector-add benchmark where the browser, OS, driver and secure context support WebGPU.
- **CPU:** automatic fallback when an accelerator is unavailable or fails initialization.

## Optional DirectML setup (Windows)

For one-click setup, double-click `start_cace_directml.bat`. It creates a separate Python 3.11 environment, installs the optional dependencies once and launches the dashboard. For manual setup, use a separate virtual environment from the CPU-only AI setup. Use Python 3.11 for the published DirectML wheel, then:

```powershell
py -3.11 -m venv .venv-directml
.\.venv-directml\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements-directml.txt
```

Run the dashboard from this environment. In **AI Accelerator**, check the reported backend. DirectML means a tensor allocation succeeded on the selected device; it does not certify every model/operator or guarantee a speedup. If DirectML initialization or an operation fails, use CPU mode. Do not install requirements-ai.txt into this environment because it selects CPU-only PyTorch wheels.

## Known limitations

- DirectML runs the AI demo, supported CACE MLP inference and isolated matrix/vector benchmarks. Runtime/operator support and performance depend on the driver and DirectML version.
- NVIDIA telemetry uses NVML. On Windows, CACE falls back to the built-in GPU Engine performance counters and reports the busiest 3D engine utilization for non-NVIDIA adapters. This is not whole-adapter utilization; temperature, power and VRAM telemetry remain unavailable on this fallback.
- The published torch-directml Windows wheel currently targets CPython 3.11; keep the DirectML environment separate from the app's general Python 3.12 environment.
- DirectML is in maintenance mode upstream; on Windows 11 24H2 or later, evaluate Windows ML for future runtime work.
- Actual support depends on Windows version, GPU model, driver and the installed DirectML/PyTorch versions.
- A detected graphics adapter is not proof that a compute backend is usable. Backend status is based on runtime initialization and device allocation.
- Physical testing on AMD, Intel and NVIDIA devices is still required before claiming device certification.
