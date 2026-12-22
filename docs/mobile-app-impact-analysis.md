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


## Lightweight and resource-efficiency requirements (mandatory)

CACE must be an on-demand diagnostic companion, not a continuously running device monitor. The product must not materially compete with the apps it measures.

### Runtime defaults
- No periodic background polling, permanent service, boot receiver, wakelock, accessibility service, VPN, device-admin component or notification listener.
- No automatic launch at boot and no always-on monitoring by default.
- Collect a snapshot only after an explicit user action. Stop sampling immediately when the user ends the test, leaves the measurement screen, or the bounded test duration expires.
- Any optional Android Usage Access feature must query only when the user opens the relevant screen or requests a refresh. Do not run a polling loop.
- Do not request unrestricted package visibility. Use user-selected APKs and platform pickers.
- No analytics, ad SDK, crash-report upload, telemetry upload or network call in the default build.
- No bundled AI model, model daemon or GPU process. Resource estimates are deterministic local calculations until an optional, explicitly requested service is designed.
- Use platform-provided device information rather than repeatedly scanning procfs/sysfs or probing hardware.
- Avoid keeping device snapshots, APK byte arrays, benchmark buffers or report histories in memory longer than needed. Stream APK input to a bounded temporary file and delete it after inspection.
- Keep UI work on the main thread minimal; run bounded parsing/benchmarks on a worker and cancel them when the user cancels or the screen is destroyed.
- Avoid large image assets, heavyweight animation, excessive dependencies and unnecessary database engines. Use a compact local store only when history is enabled.

### Explicit performance budgets
These are engineering targets to measure on supported physical devices, not claims of current performance:
- Idle background CPU: 0%; no recurring wakeups.
- Background RAM attributable to CACE: 0 MB because the app process should not be kept alive intentionally. The OS may retain a cached process after use.
- Foreground idle overhead: target median incremental CPU below 1% over a 60-second idle window on reference devices.
- Device snapshot: target completion within 1 second, with no polling loop.
- Routine foreground UI memory: target incremental PSS below 30 MB on Android reference devices; record actual measurements and disclose device/API variance.
- APK metadata inspection: bounded file size and parsing; release the temporary file and buffers after completion.
- Benchmark: explicit opt-in, bounded duration (default 5 seconds), thermal/charging warning, cancel control and cooldown recommendation; never run automatically.
- Storage: target under 25 MB installed app size excluding OS-managed runtime components; local history capped at 10 MB by default with a user setting to clear it.
- Network: 0 bytes in default offline diagnostics flows, excluding OS-level store/update traffic outside CACE control.

### Lightweight acceptance tests
- Verify the manifest contains no boot receiver, foreground service, wake lock, accessibility service, VPN or device-admin declaration unless a separately reviewed future feature requires it.
- Use Android instrumentation / Macrobenchmark and dumpsys meminfo to measure PSS, CPU, startup time, battery statistics and wakeups on physical reference devices.
- Test that all benchmark/inspection tasks stop on cancellation, screen exit and lifecycle destruction.
- Test offline operation and confirm no app-initiated network traffic in default diagnostics.
- Compare device battery level only in controlled observation windows and never claim exact CACE or third-party app energy attribution without a supported OS measurement.
- Measure release APK size, cold start, warm start, foreground idle and post-exit process state.
- Repeat tests on low-memory Android hardware; fail release if the app exceeds budgets without documented justification.
- For iOS, use Instruments and Xcode energy diagnostics to profile CACE's own process. Do not imply it can monitor other apps' private resource consumption.
