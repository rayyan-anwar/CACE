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

## Latest automated CI evidence (2026-12-24)

Current main: `de51f66cbfddb3ae473ff2c04e4689ab024d1d8e`.

- [x] PR #55 mobile impact-analysis scope and privacy/resource limits merged.
- [x] PR #56 Android APK bounds/compatibility, optional Usage Access and bounded local history merged.
- [x] Corrected seeded AppFit fuzz campaign passed: [run 51058818252](https://github.com/rayyan-anwar/CACE/actions/runs/51058818252).
- [ ] Battery Intelligence integration is under review in [PR #61](https://github.com/rayyan-anwar/CACE/pull/60), latest head `f86b19b9811953c98ec15e9db9fa889713890a3b`.
- [ ] Latest Python, native Android/iOS simulator and source-package workflows remain pending/queued: [tests 51587404979](https://github.com/rayyan-anwar/CACE/actions/runs/51587404979), [native clients 51587405011](https://github.com/rayyan-anwar/CACE/actions/runs/51587405011), [source packaging 51587404989](https://github.com/rayyan-anwar/CACE/actions/runs/51587404989).
- [x] Prior Android debug build/unit tests and iOS Simulator build passed on earlier unchanged native source: [run 50224812154](https://github.com/rayyan-anwar/CACE/actions/runs/50224812154).
- [x] Python dependency audit and CycloneDX SBOM passed on prior dependency manifests: [run 50225514405](https://github.com/rayyan-anwar/CACE/actions/runs/50225514405).

CI and simulator builds are not proof of successful operation on physical hardware. Keep platform physical-validation status pending until representative device tests are recorded.

## Validation record
Use the [support policy](support-policy.md), [known limitations](known-limitations.md), [beta validation checklist](beta-validation-checklist.md) and [v1.0.0 release gate](v1.0.0-release-gate.md) to record CI, clean-install, physical-device, privacy and tester-feedback evidence.
