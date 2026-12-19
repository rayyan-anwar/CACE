# CACE known limitations

Copyright (c) 2026 Rayyan Anwar.

This document records current product boundaries. It is intended to prevent the UI, reports and release notes from promising capabilities that the operating system or current implementation cannot guarantee.

## Browser and PWA

- Browser clients can only inspect information exposed by browser APIs. They cannot read unrestricted CPU topology, installed drivers, native application inventory or arbitrary operating-system state.
- Browser memory information, when available, is an estimate and must not be presented as exact physical RAM.
- WebGPU availability depends on browser, OS, driver, secure context and adapter support. WebGPU failure must not disable CPU analysis.
- Offline use is limited to the cached application shell and resources already available locally. First visit and initial installation require a network connection.

## Desktop

- Hardware telemetry depends on the OS and optional system tools. Missing fields remain unknown.
- CPU benchmarks are bounded samples. They are not thermal certification, long-duration stress testing or guaranteed sustained performance.
- CUDA requires compatible NVIDIA hardware and a compatible CUDA-enabled PyTorch build.
- DirectML is an optional Windows path requiring a compatible GPU, driver and optional package.
- The CPU-first path is the baseline and must work without NVIDIA GPU/CUDA.

## Mobile

- Android/iOS clients are intentionally smaller than the Python desktop dashboard.
- Android APK inspection reads selected package metadata and does not install or execute the package. AppFit rejects archives above 512 MiB, more than 100,000 ZIP entries, encrypted manifests and manifests above 8 MiB; unsupported or malformed binary XML remains unreadable.
- iOS sandboxing prevents unrestricted installed-app inventory, arbitrary package inspection and several low-level hardware measurements.
- CI debug APK and simulator builds are not equivalent to signed store-ready apps or physical-device validation.

## Compatibility and performance estimates

- GameFit compares declared requirements with observable device facts; it does not predict FPS or guarantee playability.
- ModelFit estimates memory needs from declared model weights and optional cache assumptions; it does not download, load or guarantee inference performance.
- DriverFit uses supplied/manual version information and is not a driver installer or updater.
- Unknown requirements or hardware facts must remain explicitly unknown.

## Privacy

- Reports are designed for local generation and user-controlled export.
- Review any report before sharing it. Do not include serial numbers, MAC addresses, hostnames, account identifiers, secrets or filesystem paths.
- No stable-release privacy claim should be made without reviewing the exact release build and its dependencies.
