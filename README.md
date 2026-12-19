# CACE | Compute Analysis & Evaluation

![CACE social cover: Created by Rayyan Anwar](web/cace-rayyan-anwar-social-card.svg)

**Project creator and maintainer:** [Rayyan Anwar](https://rayyan-anwar.github.io/Portfolio/)  
**Source attribution:** Copyright (c) 2026 Rayyan Anwar

CACE is a free, open-source, browser-first computing analysis platform with an optional local Python desktop dashboard. CACE has no paid tiers, checkout, subscription, payment collection or licence activation. It is CPU-first: device analysis, CPU benchmarks and the dashboard do not require an NVIDIA GPU. NVIDIA CUDA and Windows DirectML are optional acceleration paths. CUDA requires compatible NVIDIA hardware and a CUDA-enabled PyTorch build; DirectML requires Windows, a compatible GPU/driver and the optional torch-directml package.

**Website:** https://rayyan-anwar.github.io/CACE/  
**Created and maintained by:** [Rayyan Anwar](https://rayyan-anwar.github.io/Portfolio/) · [GitHub](https://github.com/rayyan-anwar) · [LinkedIn](https://www.linkedin.com/in/rayyananwar21/)

## Ways to use CACE

CACE provides three user-facing ways to run analysis. Choose the level of access that matches your needs:

| Access method | Best for | What it can analyze |
|---|---|---|
| **Browser website** | Quick checks without installing Python | Browser-visible device capabilities, local CPU vector-add benchmark, optional WebGPU benchmark and downloadable JSON report using the shared CACE device-report schema 1.2 |
| **Python desktop dashboard** | Detailed local device diagnostics | Native hardware discovery, CPU/RAM monitoring, CPU benchmarks, optional CUDA/DirectML paths, workload readiness and local reports |
| **pipx command-line interface** | Developers, support teams and automation | Hardware scan, readiness score, bottleneck and upgrade guidance, workload checks, bounded CPU benchmark, live monitoring and PDF report |

All three paths are free. CACE is CPU-first; an NVIDIA GPU is not required for browser CPU checks, the desktop dashboard's CPU mode or the CLI.

### 1. Analyze from the website

1. Open the [CACE website](https://rayyan-anwar.github.io/CACE/) in a supported browser.
2. Select **Analyze device** to inspect browser-visible capabilities.
3. Choose a benchmark size and run the CPU benchmark. If WebGPU is supported, the website can also attempt its separate WebGPU test.
4. Download the JSON report if you want to keep or share the result.

**Browser privacy and limits:** The analysis and benchmark run locally in the browser. A normal website cannot read unrestricted operating-system hardware details, installed drivers, exact physical CPU topology, or all GPU telemetry. Results are therefore a browser-level assessment, not a full native hardware scan. Review a report before sharing it.

### 2. Analyze with the Python desktop dashboard

Use the portable release package for the simplest setup:

1. Download the [CACE Portable ZIP](https://github.com/rayyan-anwar/CACE/releases/latest/download/CACE-portable-source.zip).
2. Extract the ZIP to a folder you can write to.
3. On Windows, double-click `start_cace.bat`. On macOS/Linux, open Terminal in the extracted folder and run `bash start_cace.sh`.
4. On first launch, the script creates an isolated Python 3.11/3.12 environment and installs the CPU dashboard dependencies. Internet access is needed for this initial setup.
5. Keep the terminal window open while using the dashboard. Close it to stop the local dashboard.

This runs on the user's own computer. It is not a centrally hosted service and does not automatically upload device reports.

### 3. Analyze with pipx (CLI)

The CLI is intended for terminal users and automation. Python 3.11 or newer is required. Install pipx using its [official installation guide](https://pipx.pypa.io/stable/installation/), then clone and install CACE:

```bash
git clone https://github.com/rayyan-anwar/CACE.git
cd CACE
pipx install ".[pdf]"
cace doctor
```

On Windows, if pipx is not installed, PowerShell can use:

```powershell
py -m pip install --user pipx
py -m pipx ensurepath
```

Close and reopen PowerShell after `ensurepath`, then run the clone/install commands above from the CACE repository folder. On macOS, Homebrew users can install pipx with `brew install pipx`; on Linux, use the distribution package manager or the official pipx guide.

Useful commands:

```bash
cace doctor
cace scan
cace score
cace bottleneck
cace upgrade
cace workload list
cace benchmark
cace report --pdf
cace watch
```

To install without optional PDF report support, use `pipx install .`. After pulling updated source code, run `pipx reinstall cace-compute` from the repository folder. The CLI is currently installed from the GitHub source; it is not being presented as a PyPI-published package.

### Future option: website-connected local agent

A lightweight, permission-based local agent could eventually let the website request deeper native diagnostics from a user's own computer. This is a **proposed future feature, not currently implemented**. It would require an explicit local installation, a secure localhost-only connection, clear per-scan consent, and reports that stay local unless the user chooses to export or share them. Until that feature is implemented and security-reviewed, use the desktop dashboard for native diagnostics.

## Stable release status

CACE v1.0.0 is **not yet released**. Automated CI has passed for the latest recorded main commit, but stable release remains blocked on physical-device validation, signing, external beta feedback, and the remaining gates in [docs/v1.0.0-release-gate.md](docs/v1.0.0-release-gate.md). Do not treat CI or simulator builds as proof of stable cross-platform support.

## Download and use

- **[Download CACE Portable ZIP (recommended for Windows)](https://github.com/rayyan-anwar/CACE/releases/latest/download/CACE-portable-source.zip)**. It is the primary ₹0 distribution package and includes the one-click launcher. [All release assets](https://github.com/rayyan-anwar/CACE/releases/latest) include checksums and the optional Windows Setup.exe. Current published beta: [v0.3.0-beta](https://github.com/rayyan-anwar/CACE/releases/tag/v0.3.0-beta). AppFit is merged into `main`; the next release will include it after release validation.
- [Browse source code](https://github.com/rayyan-anwar/CACE) or [download the repository ZIP](https://github.com/rayyan-anwar/CACE/archive/refs/heads/main.zip).
- [Previous CACE v0.1.0-beta release](https://github.com/rayyan-anwar/CACE/releases/tag/v0.1.0-beta) is the CPU-first baseline and predates DirectML. **CACE v1.0.0 has not been officially released.**

### Desktop launchers and Windows security

- **Windows (recommended):** Download the [portable ZIP](https://github.com/rayyan-anwar/CACE/releases/latest/download/CACE-portable-source.zip), extract it to a user-writable folder, and run `start_cace.bat`. The launcher creates an isolated Python 3.11/3.12 environment and installs CPU-only dependencies.
- **Windows Setup.exe (optional):** Available from [all release assets](https://github.com/rayyan-anwar/CACE/releases/latest). The free release is unsigned unless the maintainer configures a genuine code-signing certificate. Smart App Control may block unsigned builds. Do not disable Smart App Control or antivirus; use the portable ZIP instead.
- **macOS/Linux:** Download the platform source archive from [the latest release](https://github.com/rayyan-anwar/CACE/releases/latest), extract it, open Terminal in that folder, and run `bash start_cace.sh`. This creates `.venv`, installs CPU dependencies and launches the dashboard.
- These launchers do not bypass OS security controls. macOS Gatekeeper notarization and Linux distribution-specific package signing are separate release tasks; source launch is available without claiming native-app signing.

### Browser version
1. Open the [CACE website](https://rayyan-anwar.github.io/CACE/) on a laptop, desktop or supported mobile browser.
2. Press **Analyze device**.
3. Choose **Light** or **Standard**, run the benchmark and download the JSON report.

The browser version uses browser-visible APIs. CPU vector-add runs in a cancellable Web Worker with a 45-second hard timeout. WebGPU adapter/device initialization and submissions share a 45-second deadline; the device is released on timeout. A browser cannot inspect every physical hardware property or execute CUDA.

### Local Python dashboard
1. Install Python 3.11 or 3.12 and the Windows Python Launcher.
2. Download and extract the portable ZIP or repository ZIP.
3. On Windows, double-click `start_cace.bat`. It creates a Python 3.11/3.12 virtual environment, installs CPU dependencies only when missing, and starts the dashboard. Keep its terminal window open while using CACE.
4. For optional safe local model inference, activate `.venv` and install `requirements-ai.txt`.
5. For optional Windows DirectML GPU benchmarks and inference, double-click `start_cace_directml.bat` (Python 3.11 required) or follow [GPU acceleration setup](docs/GPU-ACCELERATION.md).

The portable release ZIP includes `start_cace.bat`. The one-click launcher is local hosting, not public cloud hosting. CACE is available while your computer and launcher are running; no NVIDIA GPU or CUDA is required for CPU mode.

The local dashboard uses native operating-system tools where available to list graphics adapters: Windows PowerShell/CIM, Linux `lspci`, and macOS `system_profiler`. Each adapter is reported with its detection evidence. Missing tools are handled without guessing hardware details. NVIDIA CUDA is checked separately through PyTorch and `nvidia-smi`. On Windows, DirectML availability is verified with a real device allocation through torch-directml; AMD/Intel adapters are never mislabeled as CUDA. CPU workloads remain the fallback.


Latest verified main commit `bbd2e5169701a0e716cbcdff4418286a8cd6699f`: the Python 3.11/3.12 matrix on Windows, macOS and Ubuntu, CPU-only safe-model test, Windows portable ZIP/checksum and unsigned installer all passed ([test run](https://github.com/rayyan-anwar/CACE/actions/runs/50464732327)); Linux/macOS source packaging passed ([package run](https://github.com/rayyan-anwar/CACE/actions/runs/50464732274)). Android debug build/unit tests and iOS Simulator build passed on the unchanged native source ([native run](https://github.com/rayyan-anwar/CACE/actions/runs/50224812154)); Python dependency audit and CycloneDX SBOM generation passed ([audit run](https://github.com/rayyan-anwar/CACE/actions/runs/50225514405)). These are automated CI results, not physical-device certification. Physical-device testing, executed accessibility review, external beta feedback and platform signing remain release-owner tasks. See the [accessibility review checklist](docs/accessibility-review-checklist.md), [beta validation checklist](docs/beta-validation-checklist.md) and [v1.0.0 release gate](docs/v1.0.0-release-gate.md).

### GameFit, ModelFit and DriverFit

- **GameFit** compares publisher/user-entered minimum RAM, free storage, logical CPU cores and GPU memory against locally observed values. Missing GPU telemetry remains unknown. It does not launch games or predict FPS.
- **ModelFit** estimates model-weight memory with a 25% planning margin and an optional user-supplied KV-cache estimate. It does not download or load models and does not guarantee runtime compatibility.
- **DriverFit** compares a driver version and vendor that the user enters with a declared minimum. It does not automatically install, update or certify drivers.
- These are transparent requirement checks, not vendor-certified compatibility tests. Do not interpret a pass as a guarantee of performance or stability.

### AppFit: pre-installation inspection (local dashboard)

- **Android APK:** Inspect APK archive metadata, native ABI folders, package name, minimum/target SDK values and declared permissions when the manifest structures are supported. Text XML and supported binary Android XML are parsed locally. Unsupported or malformed manifest fields remain unknown and are shown as unreadable, never as an empty permission list.
- **Windows EXE:** Read PE headers to identify x86, x64 or ARM64 architecture without executing the file. This is not a full installer analysis: MSI, embedded actions, signatures, runtime dependencies and all vendor requirements are not inferred.
- **Compatibility:** Compare requirements explicitly supplied by the publisher (RAM, free storage and logical CPU cores) with available device facts. Missing requirements remain unknown. A passing comparison is not a guarantee of smooth performance or application safety.
- **Privacy:** Package files are inspected locally in temporary storage, are not executed and are not automatically uploaded to a remote service.

## Available now
- Responsive desktop, tablet and mobile website.
- Browser capability profile and local CPU benchmark.
- Optional WebGPU vector-add benchmark.
- Median, best and worst execution time, throughput, checksum and full-result correctness validation for browser CPU/WebGPU vector-add runs.
- Cancellable browser CPU and WebGPU benchmarks with bounded execution deadlines.
- Downloadable JSON browser benchmark report.
- Local Python dashboard for CPU/CUDA/DirectML benchmarks, system monitoring, a PyTorch inference demo and safe local model inference.
- Extended Device Health telemetry for disk capacity/usage, battery level and charging state when the OS exposes them, plus system uptime.
- Session-only CPU/RAM/disk monitoring samples with a lightweight trend chart; samples are not written to disk or uploaded.
- Device Health Center with live CPU/RAM pressure guidance; Workload Readiness Advisor; AI model-weight memory estimator; software requirement checker; AppFit read-only APK/Windows PE metadata inspection; and manual two-device RAM/core comparison.
- Local benchmark history capped at 100 records, stored under the user's home directory and exportable as JSON.
- Best-effort graphics-adapter inventory across Windows, Linux and macOS, with per-adapter evidence source.
- Conservative CPU/CUDA/DirectML memory preflight checks, a 768 MiB dashboard safety gate for new benchmarks/inference, smaller low-resource defaults, cached hardware discovery, and hard process-level time limits for CPU, optional CUDA and DirectML benchmark workers.
- Versioned, privacy-filtered local compatibility and benchmark reports.
- Portable Windows source ZIP and SHA-256 checksum automation for published GitHub releases.

### CACE Terminal CLI

CACE includes a terminal-first CLI for developers, diagnostics and automation. It is installed with [pipx](https://pipx.pypa.io/), which keeps CACE isolated from your system Python environment. Python 3.11 or newer is required.

**1. Get the source**

```bash
git clone https://github.com/rayyan-anwar/CACE.git
cd CACE
```

**2. Install pipx**

Windows PowerShell:

```powershell
py -m pip install --user pipx
py -m pipx ensurepath
```

Close and reopen the terminal after `ensurepath`.

macOS:

```bash
brew install pipx
pipx ensurepath
```

Linux: install `pipx` with your distribution's package manager or the [official pipx installation guide](https://pipx.pypa.io/stable/installation/), then run:

```bash
pipx ensurepath
```

**3. Install CACE CLI**

Run this from the CACE repository folder:

```bash
pipx install ".[pdf]"
cace doctor
```

To install without optional PDF report support, use `pipx install .`. To update after pulling new source changes, run `pipx reinstall cace-compute` from the repository folder.

## Device intelligence limitations
- Battery telemetry depends on OS support. Desktop systems may not expose a battery; remaining-time estimates may be unavailable even when charge level is reported. Disk capacity is not the same as SSD/HDD health or SMART status.
- CPU/RAM pressure indicators are usage guidance, not hardware fault diagnosis. Battery and disk-capacity readings are best-effort OS telemetry; CACE does not claim SSD SMART health, battery wear, temperature or fan health without a supported sensor source.
- Software and workload checks are transparent heuristics, not vendor-certified compatibility checks.
- AI model memory estimates cover weights plus a 25% planning margin only; KV cache, runtime overhead, OS use and exact engine requirements vary.
- Device comparison uses user-entered RAM and logical-core counts only; it is not a performance ranking.
- Benchmark history is local to the current user profile, bounded to 100 records, and is not synced between devices.

## Honest limitations
- Browser benchmarks are indicative, not laboratory-grade. Background load, throttling, thermal state and power settings affect results.
- Browser APIs do not expose exact CPU model, physical core count, VRAM or GPU temperature consistently.
- WebGPU support depends on browser, OS, driver and secure context (HTTPS or localhost).
- The local matrix/vector benchmark engine supports CPU, NVIDIA CUDA and optional Windows DirectML. DirectML also supports the AI inference demo and safe CACE MLP inference on compatible GPU/driver combinations. Browser WebGPU remains a separate GPU compute path. Adapter inventory alone is not proof of acceleration. Windows provides best-effort peak 3D-engine utilization counters for non-NVIDIA adapters; AMD/Intel temperature, power and VRAM telemetry remain unavailable. Physical-device certification is pending.
- Python dashboard benchmarks run in isolated worker processes. The parent terminates the worker at the configured deadline; GPU driver-level faults may still outlive application-level recovery.
- Safe local model loading accepts only the documented CACE MLP v1 `.safetensors` tensor layout: `fc1.weight`, `fc1.bias`, `fc2.weight`, `fc2.bias`. Pickle-based `.pt`/`.pth` files and arbitrary model architectures are intentionally rejected. Models are not downloaded or uploaded.
- No hosted AI models, cloud GPU compute, telemetry or automatic report uploads are included.
- The Windows installer is Authenticode-signed only when the maintainer has configured a valid code-signing certificate in repository secrets. Otherwise the release workflow emits an explicitly unsigned installer; Smart App Control may block it. Use the portable ZIP and `start_cace.bat` rather than weakening Windows security. macOS Gatekeeper notarization and Linux native package signing are not yet claimed.
- A physical-device validation record template is provided at `docs/device-validation-template.json`. Complete it only after testing the named physical device; CI results are not physical-device evidence.

## Release status

`v0.3.0-beta` is a published beta, not the official stable v1.0.0 launch. The code and CI packaging checks are in place; physical-device validation, clean-machine installation checks and code signing remain explicitly unverified or optional. Do not describe CACE as v1.0.0 stable until those release gates are reviewed.

## Pending task tracker

Tasks are split by what can be completed in code/CI and what requires physical hardware or a code-signing certificate. Simulated CI is not physical-device certification.

### Software tasks
- [x] Add detailed per-device capability report with CPU/RAM, adapter/vendor, backend availability and detection evidence.
- [x] Add local AppFit inspection for Android APK manifests/permissions and Windows PE architecture, with declared-requirement comparison and explicit unknown states.
- [x] Bound AppFit manifest decompression, reject duplicate manifests and read only the PE header to keep untrusted package inspection memory-bounded.
- [x] Add conservative CPU/CUDA/DirectML system-memory preflight checks and accelerator failure reporting with CPU fallback.
- [x] Cache dashboard hardware discovery for 120 seconds, lower benchmark defaults for low-resource systems, and pause new benchmark/inference runs below 768 MiB available RAM.
- [x] Add process-isolated CPU, optional CUDA and DirectML benchmark workers with hard parent-enforced timeouts and regression tests.
- [x] Add a safe local CACE MLP v1 `.safetensors` loader with fixed architecture, tensor-key/shape/finite-value validation, 128 MiB file cap, parameter/memory caps, CPU fallback and explicit unload. Arbitrary model architectures and pickle formats remain unsupported.
- [x] Add exportable local hardware/benchmark report with schema version and explicit unavailable values.
- [x] Restrict exported hardware fields and exclude diagnostic notes/host identifiers. Reports remain local; sharing is manual.
- [x] Include OS, OS release, machine architecture, Python version, source revision when Git metadata is available, hardware/backend and benchmark workload metadata.
- [x] Add tests for missing native tools, malformed NVIDIA output, multiple adapters, CUDA-unavailable fallback, preflight and report schema. Physical hardware coverage remains separate.
- [x] Add Windows portable source-package build automation; it retains the source-run option and does not claim to be a native installer.
- [x] Build and publish the `v0.2.0-beta` portable ZIP, unsigned Windows installer and SHA-256 checksums through GitHub Actions.
- [x] Make the installer workflow derive its version and asset names from the release tag, so future beta and stable releases do not inherit a hard-coded version.

### Hardware and release validation

NVIDIA CUDA testing is optional and is not required to use or release the CPU-first application.
- [ ] Validate browser CPU benchmark on real Windows, Linux, macOS, Android and iOS devices/browsers where available.
- [ ] Validate WebGPU on real supported integrated and discrete GPUs; record browser, OS and driver versions.
- [x] NVIDIA CUDA hardware validation is not a release requirement for CPU-first use; it remains optional and untested without NVIDIA hardware.
- [ ] Verify AMD, Intel and Apple GPU inventory against additional real devices; do not claim compute execution unless a supported backend is implemented and tested.
- [ ] Test thermal throttling, low-memory conditions, interrupted runs and driver/tool absence on physical devices.
- [x] Add automated unsigned Windows installer build and SHA-256 artifact. Code signing remains pending until a valid certificate and protected signing secret are supplied.
- [x] Add a repeatable physical-device validation record template; actual device rows remain pending until testing occurs on physical hardware.
- [x] Publish the `v0.3.0-beta` GitHub Release and verify uploaded ZIP, installer and checksum assets.
- [ ] Run clean-machine install/uninstall and first-launch checks before declaring v1.0.0 stable.

### Later, conditional work
- [x] Add optional Windows DirectML acceleration for AI inference and isolated matrix/vector benchmarks, with verified device allocation and CPU fallback.
- [ ] Validate DirectML matrix/vector benchmarks on physical AMD/Intel hardware.
- [x] Add best-effort Windows GPU 3D-engine utilization telemetry for non-NVIDIA adapters.
- [ ] Add vendor-specific AMD/Intel temperature, power and VRAM telemetry; certify on physical hardware.
- [ ] Add opt-in, privacy-reviewed compatibility data collection only after consent, retention and deletion rules are defined.
- [ ] Consider hosted model/API integrations only after funding, privacy, security and usage-cost controls are ready.

## Run browser version locally
No package installation is needed. This serves the static browser experience only; it does not provide native operating-system diagnostics:
```powershell
py -m http.server 8000 -d web
```
Visit http://localhost:8000.

## Development checks
```powershell
python -m pip install -r requirements-cpu.txt
# Optional local model inference (requires PyTorch):
python -m pip install -r requirements-ai.txt
python -m pytest -q
node --check web/app.js
```
Tests cover Python code, browser WebGPU timeout behavior, browser integration contracts and the Windows portable package build. The current published `v0.3.0-beta` release includes `start_cace.bat`; a clean-machine install/uninstall and first-launch check is still required before calling a future v1.0.0 release production-ready. The CI matrix covers Windows, Linux and macOS software environments; it does not simulate physical GPUs or replace testing on real devices.

## Privacy
Browser analysis and local dashboard workloads run on the user's device. No accounts, analytics, cookies, telemetry endpoint or automatic upload are included. Review downloaded or manually submitted reports before sharing.

## Creator and attribution

CACE is created and maintained by **Rayyan Anwar**. For project updates, collaboration and professional information, visit the [creator portfolio](https://rayyan-anwar.github.io/Portfolio/), [GitHub profile](https://github.com/rayyan-anwar) or [LinkedIn](https://www.linkedin.com/in/rayyananwar21/).

## Free and open-source policy

CACE is free to use and open source. There are no paid plans, subscriptions, checkout flows, payment collection or licence activation. The project is distributed under the MIT License. See [LICENSE](LICENSE). Authorship and attribution details are in [AUTHORSHIP.md](AUTHORSHIP.md). See the [changelog](CHANGELOG.md), [support policy](docs/support-policy.md), [known limitations](docs/known-limitations.md), and [security policy](SECURITY.md) before relying on a platform-specific capability.


## Install CACE on desktop and mobile

The browser experience is packaged as an installable Progressive Web App (PWA). It can be installed from supported browsers on Windows, macOS, Linux, Android and iOS/iPadOS:

- **Android:** Open the CACE website in Chrome or another supported browser, then use the browser's **Install app** or **Add to Home screen** command.
- **iPhone/iPad:** Open the CACE website in Safari, tap **Share**, then choose **Add to Home Screen**. iOS controls the installation flow.
- **Windows/macOS/Linux:** Use the install icon in a supported desktop browser's address bar or browser menu.

The PWA caches its local application shell for repeat visits and provides an offline fallback. The first visit and initial installation require an internet connection. Browser sandbox restrictions still apply: the PWA does not provide unrestricted native CPU/GPU telemetry, installed-app inventory, or native package inspection. The Python desktop dashboard remains the path for deeper local diagnostics on Windows, macOS and Linux. Android APK inspection is performed by the desktop AppFit tool; it is not a native Android scanner.

**Native Android and iOS client source and CI build workflows exist, but signed native apps are not yet published as public release downloads.** The PWA is available for cross-platform mobile access; it does not provide unrestricted native hardware diagnostics. Physical-device validation and platform signing remain release gates. See [platform support](docs/platform-support.md), [support policy](docs/support-policy.md), and [known limitations](docs/known-limitations.md).
