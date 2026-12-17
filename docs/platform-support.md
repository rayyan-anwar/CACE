# CACE platform support

Copyright (c) 2026 Rayyan Anwar.

## Available clients

| Platform | Web/PWA | Native client | Validation |
|---|---|---|---|
| Windows | Yes | Python desktop + CLI | CI; hardware validation is device-specific |
| Linux | Yes | Python desktop + CLI | Source/package CI; distro validation pending |
| macOS | Yes | Python desktop + CLI | Source/package CI; physical-device validation pending |
| Android | Yes | Kotlin + Jetpack Compose client | Android build and unit tests passed in CI; physical-device validation pending |
| iOS/iPadOS | Yes | SwiftUI client | iOS Simulator build passed in CI; physical-device validation pending |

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

## Release gates

CI build and unit-test checks passed for the native Android and iOS clients on 2026-12-17 (workflow run [49946927735](https://github.com/rayyan-anwar/CACE/actions/runs/49946927735)). The Python test matrix and cross-platform source packaging also passed on 2026-12-17 (workflow runs [50035012366](https://github.com/rayyan-anwar/CACE/actions/runs/50035012366) and [50035012018](https://github.com/rayyan-anwar/CACE/actions/runs/50035012018)). Android debug APK and iOS Simulator app ZIP are uploaded as short-lived CI artifacts (14-day retention) on successful main-branch builds. These artifacts are for engineering validation, not store-ready releases. A platform is not fully validated until the app installs on physical hardware, representative tests are recorded, and privacy behavior is reviewed. iOS App Store distribution requires Apple signing and account processes. Do not claim native parity with the desktop Python application based only on a successful build.

## Validation record

Use the [beta validation checklist](beta-validation-checklist.md) to record CI, clean-install, physical-device, privacy and tester-feedback evidence. A build passing CI alone is not a physical-device validation result.
