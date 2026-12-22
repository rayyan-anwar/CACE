# CACE Mobile Application Impact Analysis
Copyright (c) 2026 Rayyan Anwar.

## Product goal
CACE is a persistent, user-controlled Android and iOS companion answering two separate questions:
1. Before installation: based on package metadata, publisher-declared requirements and the device profile, is the app likely to install and run acceptably?
2. After installation and use: what resource impact was actually observed on this device, during which measurement window, and with what confidence?

Never present a prediction as a measured fact. Every value must carry a source, timestamp/window, confidence and platform-availability state.

## User journey
1. User opens CACE and runs a device baseline scan.
2. User chooses an APK/app package to inspect where the OS permits it, or selects an app through an OS-provided picker.
3. CACE extracts metadata locally: package identity, version, minimum OS/API, CPU ABI, declared permissions and package size.
4. CACE compares declared requirements with device RAM, CPU, storage and capabilities. Missing requirements remain unknown.
5. CACE gives an explainable readiness result: compatible with declared requirements, possible limitations, insufficient resources, or insufficient information.
6. After installation and use, CACE collects only telemetry exposed by the OS and explicitly authorized by the user.
7. History remains local by default and can be paused, cleared or exported.

## Android: pre-install analysis
- Accept APK files through the Android Storage Access Framework (ACTION_OPEN_DOCUMENT); do not request broad storage access.
- Parse package name, version, min/target SDK, declared permissions, APK size, ABI/native libraries and available manifest metadata.
- Where supported, inspect split APKs as a set and flag missing splits. A single split must not be treated as a complete package.
- Compare against device API level, ABI, available RAM, free storage and hardware capabilities.
- Never install, execute, dex-load or fetch package code. This is metadata inspection, not a malware verdict.

## Android: post-install observation
- Offer optional Usage Access through system Settings. Explain the purpose before sending the user there.
- Use UsageStatsManager for per-package foreground duration and last-use information within OS retention limits.
- Use only public APIs for memory. If per-package PSS is unavailable or restricted, show Unavailable.
- Android does not provide a reliable arbitrary-app per-package battery-energy meter to ordinary apps on all devices. Show OS-provided attribution only where supported. Otherwise show device-level battery change during a clearly labelled foreground observation window, with brightness, radios, charging and background activity listed as confounders. Never label it exact app battery consumption.
- CPU and thermal metrics are shown only where public APIs expose them. Otherwise show Unavailable.
- Usage Access is optional and revocable. No Accessibility Service, device administrator, VPN, root, Shizuku or hidden/system permissions.

## iOS / iPadOS capability boundary
Apple's sandbox and public APIs do not permit CACE to inspect arbitrary installed apps, enumerate all third-party apps, read their private memory/CPU use, or obtain exact per-app battery energy. The iOS experience must therefore be distinct:
- Device profile: model family where available, OS version, logical CPU count, total physical memory, app-accessible storage and battery level while CACE is active.
- Compare user-provided requirements or published developer specifications against the device profile.
- Analyze an app only when the user supplies a supported package/specification file or manually enters declared requirements. Do not imply CACE can inspect arbitrary App Store binaries.
- Measure CACE's own process and bounded benchmarks, not another app's private resource use.
- Show cross-app telemetry as Not available on iOS unless Apple exposes it through a supported public API or user-shared system report.
- No private frameworks, jailbreak or unsupported background monitoring.

## Shared app assessment report
Include app identity, package/version and metadata source; package size and installed-size estimate only when the OS provides it; declared OS/ABI requirements; device OS/API, CPU architecture, RAM and free storage where exposed; compatibility checks (pass/warning/fail/unknown); permission groups; CPU/memory/storage/battery values tagged measured, OS-reported, estimated or unavailable; observation interval, sampling method, foreground/background and charging state; confidence and limitations; privacy and deletion/export controls.

Each metric uses this conceptual envelope:
{ value, unit, source, measurement: measured | os_reported | estimated | unavailable, confidence, observed_at, window_seconds, notes }

## Estimation rules
- APK download size is not installed size.
- Manifest metadata cannot reveal true runtime RAM, CPU load, network traffic, GPU load or battery drain.
- Pre-install estimates require a labelled model trained on consented device/app measurements and must include a range, confidence and model version. Until that dataset exists, report compatibility signals and unknowns only.
- Runtime measurements must note charging, screen brightness, network, refresh rate, thermal throttling and other confounders.
- Never promise exact battery-life impact before installation.

## Delivery stages
### A. Beta foundation
Retain current Android APK metadata inspector and device snapshot. Add explicit readiness categories, per-field provenance, permission rationale, local-only assessment history, deletion/export and physical Android validation.

### B. Android runtime insights
Add optional Usage Access onboarding and foreground-time history. Add supported OS-reported memory/process metrics where available. Add battery observation windows with honest device-level labelling when per-app attribution is unavailable. Test OEM variation, permission revocation and background restrictions.

### C. iOS companion
Deliver device profile, user-supplied requirement comparison, own-process diagnostics and report sharing. Clearly mark cross-app telemetry unavailable unless Apple adds a supported public API.

### D. Calibrated estimates
Collect opt-in, privacy-reviewed measurements. Train and validate per-device-class estimates for app CPU/RAM/battery ranges. Publish model provenance, confidence intervals, limitations and opt-out controls.

## Release acceptance criteria
- No unsupported claims about exact per-app battery or RAM use.
- Every value identifies measured, OS-reported, estimated or unavailable.
- APK inspection is bounded, read-only and never executes packages.
- Usage Access is optional, explained and revocable.
- No broad package visibility permission by default.
- Local history can be paused, deleted and exported.
- iOS uses public APIs only and makes no cross-app monitoring claims.
- Unit, instrumentation and physical-device tests cover supported Android API levels and multiple OEM families.
- Play Store and App Store policy review completed before submission.
