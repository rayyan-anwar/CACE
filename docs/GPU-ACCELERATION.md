# Copyright (c) 2026 Rayyan Anwar
# CACE GPU acceleration

CACE keeps CPU mode as the reliable baseline. GPU adapter detection, GPU compute availability and GPU telemetry are separate capabilities.

## Available GPU paths

- **NVIDIA CUDA:** isolated matrix/vector benchmarks and supported PyTorch inference, when compatible NVIDIA drivers and CUDA-enabled PyTorch are installed.
- **Windows DirectML:** optional PyTorch inference acceleration for compatible AMD, Intel or NVIDIA graphics adapters. CACE verifies the backend by allocating a real tensor on the DirectML device. The current DirectML integration covers the AI inference demo and safe CACE MLP loader; matrix/vector benchmark integration is not yet implemented.
- **Browser WebGPU:** browser-based GPU vector-add benchmark where the browser, OS, driver and secure context support WebGPU.
- **CPU:** automatic fallback when an accelerator is unavailable or fails initialization.

## Optional DirectML setup (Windows)

Use a separate virtual environment from the CPU-only AI setup. Install Python 3.11 or 3.12, then:

```powershell
python -m venv .venv-directml
.\.venv-directml\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements-directml.txt
```

Run the dashboard from this environment. In **AI Accelerator**, check the reported backend. DirectML means a tensor allocation succeeded on the selected device; it does not certify every model/operator or guarantee a speedup. If DirectML initialization or an operation fails, use CPU mode. Do not install requirements-ai.txt into this environment because it selects CPU-only PyTorch wheels.

## Known limitations

- DirectML currently accelerates the AI demo and the supported CACE MLP inference path, not the isolated matrix/vector benchmark runner.
- AMD/Intel utilization, temperature, power and VRAM telemetry are not currently exposed by the dashboard. NVIDIA telemetry uses NVML.
- Actual support depends on Windows version, GPU model, driver and the installed DirectML/PyTorch versions.
- A detected graphics adapter is not proof that a compute backend is usable. Backend status is based on runtime initialization and device allocation.
- Physical testing on AMD, Intel and NVIDIA devices is still required before claiming device certification.
