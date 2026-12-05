# CACE | Compute Analysis & Evaluation

CACE is an open-source, browser-first computing analysis platform with an optional local Python desktop dashboard. It inspects available device capabilities and runs CPU workloads locally. NVIDIA CUDA workloads are optional and require compatible hardware, drivers and a CUDA-enabled PyTorch build.

**Website:** https://rayyan-anwar.github.io/CACE/

## Download and use

- **[Download the complete repository as ZIP](https://github.com/rayyan-anwar/CACE/archive/refs/heads/main.zip)**
- [Browse source code](https://github.com/rayyan-anwar/CACE)

### Browser version
1. Open the [CACE website](https://rayyan-anwar.github.io/CACE/) on a laptop, desktop or supported mobile browser.
2. Press **Analyze device**.
3. Choose **Light** or **Standard**, run the benchmark and download the JSON report.

The browser version uses browser-visible APIs. CPU vector-add runs in a Web Worker; WebGPU is optional. A browser cannot inspect every physical hardware property or execute CUDA.

### Local Python dashboard (Windows)
1. Install Python 3.11 or newer.
2. Download and extract the ZIP.
3. Run `setup_cace.bat` once.
4. Run `run_cace.bat`.

The local dashboard uses native operating-system tools where available to list graphics adapters:
- Windows: PowerShell/CIM
- Linux: `lspci` when installed
- macOS: `system_profiler`

If those tools are unavailable, CACE reports that adapter details could not be read. It does not invent VRAM or driver data. NVIDIA CUDA availability is checked separately through PyTorch and `nvidia-smi`; AMD, Intel and Apple adapters are inventoried but are not treated as CUDA devices. CPU workloads remain the fallback.

## Available now
- Responsive desktop, tablet and mobile website.
- Browser capability profile and local CPU benchmark.
- Optional WebGPU vector-add benchmark.
- Median, best and worst execution time, throughput and correctness checksum.
- Downloadable JSON browser benchmark report.
- Local Python dashboard for CPU/CUDA benchmarks, system monitoring and a small randomly initialized PyTorch inference demo.
- Cross-platform best-effort graphics-adapter inventory in the local Python dashboard.

## Honest limitations
- Browser benchmarks are indicative, not laboratory-grade. Background load, throttling, thermal state and power settings affect results.
- Browser APIs do not expose exact CPU model, physical core count, VRAM or GPU temperature consistently.
- WebGPU support depends on browser, OS, driver and secure context (HTTPS or localhost).
- The local CUDA engine supports NVIDIA CUDA through compatible PyTorch only. Detecting an AMD/Intel/Apple adapter does not mean the CUDA engine can use it.
- No hosted AI models, cloud GPU compute, telemetry or automatic report uploads are included.
- A native signed installer and real-device compatibility certification are not yet provided. The Python dashboard currently runs from source in a local virtual environment.

## Run browser version locally
No package installation is needed:
```powershell
py -m http.server 8000 -d web
```
Visit http://localhost:8000.

## Development checks
```powershell
python -m pip install -r requirements-cpu.txt
python -m pytest -q
node --check web/app.js
```
Tests cover the Python code and browser app's static integration contract. They do not simulate physical GPUs or replace testing on real devices.

## Roadmap
1. Browser CPU/WebGPU capability and benchmark workflows.
2. Opt-in compatibility reports and a transparent hardware/workload dataset.
3. Signed optional local runner for detailed CPU/NVIDIA CUDA diagnostics.
4. Hosted AI model/API integrations only when funding, privacy, security and usage-cost controls are ready.

## Privacy
Browser analysis and local dashboard workloads run on the user's device. No accounts, analytics, cookies, telemetry endpoint or automatic upload are included. Review downloaded or manually submitted reports before sharing.

## License
MIT. See [LICENSE](LICENSE).
