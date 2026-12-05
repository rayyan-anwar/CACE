# CACE — CUDA AI Computing Engine

CACE is a local-first Windows 11 GPU/CPU computing dashboard. It detects available hardware, uses PyTorch CUDA when a compatible runtime is installed, falls back to NumPy/CPU, measures real execution time, and offers a small local inference demonstration.

## MVP status and scope

This release implements hardware discovery, CPU computation, optional PyTorch CUDA computation, synchronized matrix benchmarks, vector benchmarks, NVML monitoring, a Streamlit dashboard, JSON report export, and automated tests.

**Important:** This workspace may not contain Windows, an NVIDIA GPU, an NVIDIA driver, or a CUDA-enabled PyTorch build. CUDA code is therefore capability-gated and must be validated on the target PC. CACE never fabricates GPU metrics or speedups. The custom Numba kernel is optional; a compiled CUDA C++ extension is not included in this MVP because building it requires a matching local CUDA Toolkit, compiler, and PyTorch ABI.

## Features

- CPU model, logical/physical cores, RAM, NVIDIA GPU, VRAM, driver, PyTorch and CUDA detection.
- CPU matrix multiplication, vector addition, reduction, and elementwise operations.
- PyTorch CUDA matrix multiplication and vector addition when CUDA is available, with synchronized GPU benchmark timing.
- Warm-up and `torch.cuda.synchronize()` around GPU timing.
- CPU/GPU benchmark comparison in GFLOPS with local JSON export.
- Local PyTorch neural-network inference demo (randomly initialized; no model download).
- CPU/RAM metrics and optional NVML GPU utilization, temperature, power and VRAM.
- Dark Streamlit dashboard with Overview, Benchmarks, AI Accelerator, Monitoring, Diagnostics and Settings.
- Conservative workload limits and graceful CUDA OOM handling.

## Architecture

- `core/`: hardware discovery and safety limits.
- `cpu_engine/`: NumPy compute backend.
- `cuda_engine/`: PyTorch CUDA operations and optional Numba kernel.
- `benchmark/`: common benchmark runner.
- `ai_engine/`: local PyTorch inference demo.
- `monitoring/`: psutil and NVML metrics.
- `dashboard/`: Streamlit interface.
- `reports/`: local report export.
- `tests/`: hardware-independent CPU and detection tests.

## Windows 11 installation

1. Install 64-bit Python 3.11 from https://www.python.org/downloads/windows/ and enable **Add Python to PATH**.
2. Extract the CACE folder.
3. Double-click `setup_cace.bat`. It creates `.venv` and installs CPU-safe dependencies.
4. For CPU-only mode, optionally run `pip install torch` inside `.venv` to enable the AI demo on CPU.
5. For NVIDIA acceleration, install/update the official NVIDIA driver, then use https://pytorch.org/get-started/locally/ to choose the supported Windows/Pip/Python/CUDA wheel. Run that command in the activated `.venv`. Do not blindly install a CUDA Toolkit.
6. Double-click `run_cace.bat`. Streamlit opens the local dashboard in your browser.
7. Run `detect_gpu.bat` for a command-line hardware report.

CUDA requirements: an NVIDIA GPU supported by the selected PyTorch build, a compatible NVIDIA driver, and a CUDA-enabled PyTorch wheel. The CUDA Toolkit is not required for prebuilt PyTorch CUDA wheels. It is required, along with a C++ toolchain, if you later compile custom CUDA C++ extensions.

## CPU-only installation

```powershell
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements-cpu.txt
pip install torch
python -m streamlit run app.py
```

Without PyTorch, core CPU benchmarks and hardware/system monitoring still work; the AI demo reports the missing dependency.

## Benchmarking

Open **Benchmarks**, select a matrix dimension or vector length and repeat count, then run the benchmark. CPU results always run. CUDA results are added only when PyTorch reports CUDA available; CUDA vector data is allocated on the GPU before timing so transfer overhead is not mixed into kernel throughput. The first GPU operation is warmed up and GPU work is synchronized before timing. The app reports the fastest measured sample, execution time and calculated GFLOPS. Results vary with thermal state, background load, BLAS libraries, precision and hardware.

Do not compare results from different matrix sizes, precision modes, or machines as if they were equivalent. The current benchmark uses float32.

## Monitoring

CPU/RAM are read with psutil. GPU telemetry uses NVML via `pynvml`; if the driver or NVML is unavailable, the dashboard explicitly marks those values unavailable. The monitoring page is snapshot-based and refreshes on rerun.

## Tests

```powershell
.venv\Scripts\Activate.ps1
pip install pytest
python -m pytest -q
```

Tests validate CPU functionality without requiring CUDA. CUDA execution requires a suitable physical test machine and is not simulated by the test suite.

## Troubleshooting

- **`py` or Python not found:** install Python 3.11+ and enable PATH.
- **`nvidia-smi` not found:** install the NVIDIA driver for your GPU and restart Windows.
- **GPU visible but CUDA false:** install a CUDA-enabled PyTorch wheel compatible with your driver; the standard CPU wheel cannot access CUDA.
- **CUDA out of memory:** lower matrix dimension or batch size and close other GPU workloads.
- **NVML unavailable:** update the NVIDIA driver; CUDA compute can still work even if NVML telemetry is unavailable.
- **Streamlit not found:** activate `.venv` and run `pip install -r requirements-cpu.txt`.
- **Port already in use:** run `python -m streamlit run app.py --server.port 8502`.

## Screenshots

Run the dashboard, navigate to each section, and use Windows Snipping Tool (`Win+Shift+S`) to capture Overview, Benchmarks, Monitoring and Diagnostics. Store captures under `assets/screenshots/` if desired.

## Privacy and safety

All computations run locally. Benchmark exports are saved under `reports/`. CACE does not upload telemetry, alter GPU clocks, overclock hardware, modify drivers, or require administrator privileges. Use trusted local model files only; model loading is not exposed in this MVP.

## License

MIT. See `LICENSE`.
