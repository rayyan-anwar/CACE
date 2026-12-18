# CACE platform support

Copyright (c) 2026 Rayyan Anwar.

## Available clients

| Platform | Web/PWA | Native client | Automated validation | Physical validation |
|---|---|---|---|---|
| Windows | Yes | Python desktop + CLI | Python 3.11/3.12 CI and portable/installer packaging passed | Pending |
| Linux | Yes | Python desktop + CLI | Python 3.11/3.12 CI and source archive packaging passed | Pending |
| macOS | Yes | Python desktop + CLI | Python 3.11/3.12 CI and source archive packaging passed | Pending |
| Android | Yes | Kotlin + Jetpack Compose client | Android debug build and unit tests passed in CI | Pending |
| iOS/iPadOS | Yes | SwiftUI client | iOS Simulator build passed in CI | Pending |

## Native mobile capabilities

### Android
- Device model, OS/API, logical CPU count, RAM, app-accessible storage and battery where available.
- Bounded CPU workload benchmark.
- User-selected APK manifest metadata: package/version, min/target SDK and requested permissions.
- APK inspection never installs or executes a selected package.
- No runtime permission, account, analytics SDK, or automatic upload.

### iOS/iPadOS
- Public-API device and OS summary, logical CPU count, physical memory, filesystem capacity and battery when available.
- Bounded local CPU workload and shareable text and schema 1.2 JSON reports.
- iOS sandboxing prevents unrestricted installed-app inventory, arbitrary app inspection, thermal sensor access and low-level hardware counters.

## PWA behavior and limits
- First visit and installation require network access; the local app shell is cached for repeat visits.
- Device checks and benchmarks depend on browser APIs available on that device.
- Browser/PWA clients cannot inspect arbitrary installed applications, unrestricted CPU/GPU topology, drivers or native package state.
- WebGPU is optional and depends on browser, OS, driver and secure context.
- Reports remain local unless the user explicitly shares or exports them. Browser JSON downloads use the shared `cace.device-report` schema 1.2; browser memory is labelled as an estimate, not exact physical RAM.

## Automated CI evidence
- Main-branch Python tests, CPU-only safe-model test, Windows portable ZIP/checksum/installer packaging and Python 3.11/3.12 matrix passed on [run 50224812030](https://github.com/rayyan-anwar/CACE/actions/runs/50224812030).
- Linux and macOS source archive packaging passed on [run 50224811976](https://github.com/rayyan-anwar/CACE/actions/runs/50224811976).
- Android debug build/unit tests and iOS Simulator build passed on [run 50224812154](https://github.com/rayyan-anwar/CACE/actions/runs/50224812154).
- Browser/PWA deployment passed on [run 49946894337](https://github.com/rayyan-anwar/CACE/actions/runs/49946894337).

CI and simulator builds are not proof of successful installation or operation on physical hardware. These clients are not yet feature-equivalent: the Android/iOS native clients are intentionally smaller than the Python desktop dashboard. Do not claim a platform as fully validated until representative physical-device tests are recorded. iOS App Store distribution requires Apple signing and account processes.

## Validation record
Use the [support policy](support-policy.md), [known limitations](known-limitations.md), [beta validation checklist](beta-validation-checklist.md) and [v1.0.0 release gate](v1.0.0-release-gate.md) to record CI, clean-install, physical-device, privacy and tester-feedback evidence.
