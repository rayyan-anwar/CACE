# CACE platform support

Copyright (c) 2026 Rayyan Anwar.

## Available now

| Platform | Browser/PWA access | Native local diagnostics |
|---|---|---|
| Windows | Responsive website and installable PWA | Python dashboard, CLI, AppFit EXE inspection |
| macOS | Responsive website and installable PWA | Python dashboard and CLI; physical-device validation pending |
| Linux | Responsive website and installable PWA | Python dashboard and CLI; distribution validation pending |
| Android | Responsive website and installable PWA where supported | Not implemented; APK inspection is currently performed by desktop AppFit |
| iOS/iPadOS | Safari website and Add to Home Screen web app | Not implemented |

## PWA behavior and limits

- The app shell is cached for repeat visits. The first load requires network access.
- Offline mode serves the cached application shell. Device checks and benchmarks still depend on browser APIs available on that device.
- A browser/PWA cannot inspect arbitrary installed applications, unrestricted CPU/GPU topology, drivers, thermal sensors, or native package state.
- WebGPU is optional and depends on browser, operating system, driver and secure context.
- Reports remain local unless a user manually exports or shares them.

## Native application roadmap

1. **Android:** Native Kotlin app, permission-minimal device inventory, supported Android system telemetry, local benchmark runner, APK metadata inspection and export. No silent package execution or upload.
2. **iOS/iPadOS:** Swift/SwiftUI app using Apple-public APIs, on-device benchmarks and transparent capability reporting. iOS sandboxing prevents unrestricted inspection of other apps and hardware internals.
3. **Desktop packaging:** Signed/notarized installers for Windows, macOS and supported Linux distributions, followed by clean-machine installation tests.
4. **Parity:** Shared report schema and benchmark definitions across clients, with platform-specific capability flags and explicit unknown states.

## Release gates

Native apps are not complete until they build in platform CI, pass automated tests, install on physical devices, and complete a documented validation record. Android requires Android SDK/emulator and physical-device checks. iOS builds require macOS/Xcode; App Store distribution additionally requires Apple's signing and developer account processes. Do not claim native support based only on the PWA.
