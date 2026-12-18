# CACE support policy

Copyright (c) 2026 Rayyan Anwar.

## Project status

CACE is pre-1.0 software. The current published release is a beta. The v1.0.0 target matrix below is a proposed validation target, not a claim that every listed environment has passed physical-device testing.

## Target environments for v1.0.0

| Client | Target environment | Runtime / baseline | Validation status |
|---|---|---|---|
| Python desktop and CLI | Windows 11 x64, mainstream Linux x64, macOS x64/arm64 | Python 3.11 or 3.12 | CI matrix passes; physical systems pending |
| Browser/PWA | Current stable Chrome, Edge, Firefox and Safari on supported desktop/mobile OSes | Browser APIs, secure context for WebGPU | Automated browser checks pass; full browser/device matrix pending |
| Android native | Android 8.0/API 26 or newer | ARM64 preferred; APK is currently debug CI output | Physical validation and signed release pending |
| iOS/iPadOS native | iOS/iPadOS 16.0 or newer | Apple-supported device architectures | Simulator build passes; signed physical validation pending |

The supported list may be narrowed before v1.0.0 if test evidence does not cover a target. CACE will not claim feature parity across clients.

## Support channels

- Report reproducible bugs and feature requests through [GitHub Issues](https://github.com/rayyan-anwar/CACE/issues).
- For security-sensitive reports, use GitHub's private vulnerability reporting feature if it is enabled for this repository. Do not publish exploit details or personal diagnostic reports in public issues.
- Include CACE version/commit, OS version, client type, steps to reproduce, expected behavior and actual behavior.
- Remove hostnames, usernames, serial numbers, MAC addresses, tokens and filesystem paths from logs and reports before sharing.

## Response and maintenance

This is a maintainer-led open-source project. No guaranteed response time, service-level agreement, commercial support or compatibility warranty is offered. Issues are triaged by severity and reproducibility. Critical security and data-loss reports take priority.

## Known support boundaries

- Browser/PWA analysis is limited to browser-exposed APIs and cannot perform unrestricted native hardware or installed-app inspection.
- Android/iOS native clients intentionally expose fewer capabilities than the Python desktop dashboard.
- CUDA and DirectML are optional acceleration paths. CPU mode must remain usable without NVIDIA hardware.
- Benchmark scores are workload-specific samples, not FPS predictions, hardware certifications or sustained-performance guarantees.
- Missing sensor, driver or OS data is reported as unknown rather than guessed.
- APK/PE inspection reads metadata only; CACE does not install or execute inspected applications.

## End-of-life and breaking changes

Before a stable release, the maintainer will document the support window and migration policy. Until then, interfaces and report fields may change between beta releases. Schema changes must be versioned and documented.
