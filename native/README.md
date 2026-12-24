# CACE native mobile clients

Copyright (c) 2026 Rayyan Anwar.

These are native starter clients, separate from the installable PWA.

## Android

- Project: `native/android`
- Kotlin + Jetpack Compose; min Android 8.0 (API 26), target API 35.
- Device snapshot: model, Android version, logical CPU count, memory, app-accessible storage and battery when available.
- CPU benchmark: bounded local square-root workload.
- APK Inspector: user-selected APK metadata, declared permissions, download size, minimum Android API compatibility and native ABI compatibility. ABI ZIP inspection is bounded to 100,000 entries; incomplete scans are reported as unknown. It never installs or executes the selected APK.
- APK staging is capped at 512 MiB and rejects oversized input before writing beyond the limit.
- Optional Android Usage Access reports OS-reported foreground duration over the last 7 days after the user enables it in Settings. It does not claim per-app CPU, RAM or exact battery use.
- Recent device snapshots, APK assessments, benchmark results and explicitly requested usage summaries are stored locally (maximum 40 records, 64 KiB per record). History can be paused, exported or cleared in-app; records survive app updates.
- Local history is not backed up or synced. Android removes private app data on uninstall or when app data is cleared. Export reports before uninstalling.
- Exports a local JSON report using the shared `cace.device-report` schema 1.2 contract.
- No dangerous runtime permission, analytics SDK, account, background service or upload endpoint is included. Optional Usage Access is a user-granted special app access, not required for core diagnostics.

Build with JDK 17, Android SDK platform 35 and Gradle 8.9:

```sh
gradle -p native/android :app:assembleDebug :app:testDebugUnitTest
```

## iOS / iPadOS

- Project specification: `native/ios/project.yml` (XcodeGen).
- SwiftUI app targeting iOS 16+ and iPadOS.
- Device snapshot uses public ProcessInfo, UIDevice and FileManager APIs.
- CPU benchmark is local and bounded; reports use the native share sheet.
- The share sheet includes a portable schema 1.2 JSON report; platform-unavailable telemetry is left unknown.
- iOS sandbox rules prevent unrestricted inspection of other apps or detailed hardware counters.
- Device snapshots and CPU benchmark summaries are stored in local UserDefaults history (maximum 40 records). History can be paused, exported or cleared in-app. Records survive app updates but are removed on uninstall. Backup/restore and cross-app assessment history are not implemented.

Generate and build with Xcode and XcodeGen:

```sh
cd native/ios
xcodegen generate
xcodebuild -project CACEiOS.xcodeproj -scheme CACEiOS -sdk iphonesimulator -destination 'generic/platform=iOS Simulator' CODE_SIGNING_ALLOWED=NO build
```

## Limits and validation

These first native clients are a functional baseline, not feature parity with the desktop Python application. Android and iOS report sharing includes the shared `cace.device-report` JSON schema 1.2 alongside a readable text report. Physical-device validation remains pending. The Android APK inspector reports only manifest metadata exposed by Android's package parser; it is not a malware scanner or safety verdict. iOS reports only information Apple makes available to ordinary apps.

CI builds are not a substitute for installation and validation on physical devices. Record real-device model, OS version, test date and outcomes before describing a platform as fully validated. Do not upload diagnostic data automatically.

## Mobile application impact analysis

The next mobile product capability is specified in [Mobile Application Impact Analysis](../docs/mobile-app-impact-analysis.md). The specification separates pre-install compatibility checks from post-install observations and distinguishes measured, OS-reported, estimated and unavailable values. Android can optionally use user-granted Usage Access for foreground-time history; exact per-app battery energy and per-app memory are not universally exposed. iOS remains limited to public APIs and user-supplied requirements; arbitrary cross-app inspection is not available to ordinary iOS apps. This specification is a delivery contract, not a claim that these future capabilities are already implemented.
