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

### Local Python dashboard
1. Install Python 3.11 or newer.
2. Download and extract the ZIP.
3. On Windows, run `setup_cace.bat` once, then `run_cace.bat`.

The local dashboard uses native operating-system tools where available to list graphics adapters: Windows PowerShell/CIM, Linux `lspci`, and macOS `system_profiler`. Missing tools are handled without guessing hardware details. NVIDIA CUDA is checked separately through PyTorch and `nvidia-smi`; AMD, Intel and Apple adapters are inventoried but are not treated as CUDA devices. CPU workloads remain the fallback.

## Available now
- Responsive desktop, tablet and mobile website.
- Browser capability profile and local CPU benchmark.
- Optional WebGPU vector-add benchmark.
- Median, best and worst execution time, throughput and correctness checksum.
- Downloadable JSON browser benchmark report.
- Local Python dashboard for CPU/CUDA benchmarks, system monitoring and a small randomly initialized PyTorch inference demo.
- Best-effort graphics-adapter inventory across Windows, Linux and macOS.

## Honest limitations
- Browser benchmarks are indicative, not laboratory-grade. Background load, throttling, thermal state and power settings affect results.
- Browser APIs do not expose exact CPU model, physical core count, VRAM or GPU temperature consistently.
- WebGPU support depends on browser, OS, driver and secure context (HTTPS or localhost).
- The local CUDA engine supports NVIDIA CUDA through compatible PyTorch only. Detecting an AMD/Intel/Apple adapter does not mean the CUDA engine can use it.
- No hosted AI models, cloud GPU compute, telemetry or automatic report uploads are included.
- A native signed installer and real-device compatibility certification are not yet provided. The Python dashboard currently runs from source in a local environment.

## Pending task tracker

Tasks are deliberately split by what can be completed in code/CI and what requires access to physical hardware or paid signing credentials. Do not mark hardware validation as complete based only on simulated CI.

### Software tasks
- [ ] Add detailed per-device capability report: CPU, RAM, adapter/vendor, driver visibility, backend availability and evidence source.
- [x] Add conservative CPU/CUDA memory preflight checks and graceful CUDA fallback. Timeouts remain a future improvement.
- [ ] Add a real local AI model loading path with model selection, explicit download/storage consent, memory checks and CPU fallback. Keep optional; do not bundle large model weights.
- [x] Add exportable local hardware/benchmark report with schema version and explicit unavailable values.
- [x] Restrict exported hardware fields and exclude diagnostic notes/host identifiers. Reports remain local; sharing is manual.
- [x] Include OS, Python, hardware/backend and benchmark workload metadata. Exact source revision and run-condition capture remain future improvements.
- [ ] Expand automated tests for missing OS tools, malformed command output, multiple adapters, no-GPU systems and CUDA-unavailable systems. Preflight and report schema tests are now included.
- [ ] Add packaging/build automation for a Windows desktop release; retain a source-run option.
- [ ] Add release documentation and a checksum for downloadable artifacts.

### Hardware and release validation
- [ ] Validate browser CPU benchmark on real Windows, Linux, macOS, Android and iOS devices/browsers where available.
- [ ] Validate WebGPU on real supported integrated and discrete GPUs; record browser, OS and driver versions.
- [ ] Validate NVIDIA CUDA execution on a real NVIDIA device with compatible driver and CUDA-enabled PyTorch.
- [ ] Verify AMD, Intel and Apple GPU inventory against real devices; do not claim compute execution unless a supported backend is implemented and tested.
- [ ] Test thermal throttling, low-memory conditions, interrupted runs and driver/tool absence.
- [ ] Produce and test a signed Windows installer. Requires a code-signing certificate; unsigned local builds can be tested before that.
- [ ] Establish a repeatable compatibility test matrix and publish only verified results.

### Later, conditional work
- [ ] Add opt-in, privacy-reviewed compatibility data collection only after consent, retention and deletion rules are defined.
- [ ] Consider additional GPU backends only when target hardware and maintainable dependencies are available.
- [ ] Consider hosted model/API integrations only after funding, privacy, security and usage-cost controls are ready.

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

## Privacy
Browser analysis and local dashboard workloads run on the user's device. No accounts, analytics, cookies, telemetry endpoint or automatic upload are included. Review downloaded or manually submitted reports before sharing.

## License
MIT. See [LICENSE](LICENSE).
