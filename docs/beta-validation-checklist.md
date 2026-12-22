# CACE beta validation checklist

Copyright (c) 2026 Rayyan Anwar.

This checklist distinguishes automated checks from physical-device and release-owner validation. Source compilation is not proof of real-device reliability.

## Latest automated CI evidence (2026-12-22)

Current main commit: `a745b64f367e58646f858ef7b842b839c5aa4bb3`.

- [ ] Full Python 3.11/3.12 Windows/macOS/Ubuntu matrix plus CPU-only safe-model test: first attempt [run 51058902546](https://github.com/rayyan-anwar/CACE/actions/runs/51058902546) had successful Windows/Ubuntu jobs but macOS jobs were cancelled; a retry is queued. Do not mark the full matrix green until all six platform/version jobs pass.
- [x] Linux/macOS source archive packaging: [run 51058902590](https://github.com/rayyan-anwar/CACE/actions/runs/51058902590), both jobs passed on current main.
- [x] Corrected seeded 10-minute AppFit coverage-guided fuzz campaign: [run 51058818252](https://github.com/rayyan-anwar/CACE/actions/runs/51058818252), successful on harness-fix commit `a90eef11f54736366d1b0e034720691c1a89028e`. The seed corpus is now passed to libFuzzer. This does not replace independent adversarial review.
- [x] Android debug build/unit tests and iOS Simulator build: [run 50224812154](https://github.com/rayyan-anwar/CACE/actions/runs/50224812154), successful on unchanged native source.
- [x] Python dependency vulnerability audit and CycloneDX SBOM: [run 50225514405](https://github.com/rayyan-anwar/CACE/actions/runs/50225514405), successful on unchanged dependency manifests.
- [x] APK archive/XML parser hardening and report-path redaction regression tests passed in the latest Python matrix.
- [x] Accessibility and responsive review procedure: [accessibility checklist](accessibility-review-checklist.md).

Automated CI does not certify physical hardware, signed distribution, accessibility on real assistive technology, or clean-machine install/uninstall behavior. The PWA deployment has not been re-run because the latest commits changed the fuzz harness and documentation only.

## Physical device checks

Record device make/model, OS version, app build/commit, date, tester, outcome and issue references using [device-validation-template.json](device-validation-template.json). Do not upload private diagnostics without explicit consent.

### Windows
- [ ] Clean user account: portable ZIP extraction and first launch.
- [ ] Install/uninstall the unsigned installer; record Defender/Smart App Control behavior without disabling protections.
- [ ] CPU-only diagnostics and benchmark on a system without NVIDIA GPU.
- [ ] Confirm exported JSON contains no hostname, serial number, MAC address or local filesystem path.
- [ ] Verify low-memory guard, timeout and cancellation behavior on an 8 GB system.

### macOS and Linux
- [ ] Launch on clean supported physical systems.
- [ ] Confirm missing optional OS tools do not crash detection or invent hardware.
- [ ] CPU benchmark, report export, permissions and shutdown.
- [ ] Verify distribution-specific instructions and archive checksums.

### Android
- [ ] Install on a physical Android 8+ device and a current device.
- [ ] Device snapshot, bounded CPU benchmark, report sharing and JSON schema inspection.
- [ ] APK picker inspects a selected sample but never installs or executes it.
- [ ] Confirm no unexpected permission prompts, network upload or background activity.

### iOS/iPadOS
- [ ] Install signed development build on physical iPhone and iPad where available.
- [ ] Device snapshot, CPU benchmark, share sheet and JSON schema inspection.
- [ ] Confirm unsupported telemetry remains unknown and no diagnostics are uploaded.
- [ ] Verify lifecycle, thermal behavior and memory pressure.

## Beta feedback and stable release
- [ ] Collect consent-based feedback from 20–50 external testers across the declared support matrix.
- [ ] Triage crashes, incorrect readings, accessibility issues and installation failures.
- [ ] Resolve P0/P1 defects and rerun the complete automated matrix.
- [ ] Verify exact release artifacts, checksums, dependency/license notices and download links.
- [ ] Configure and verify Windows Authenticode signing only with a valid certificate and timestamping credentials.
- [ ] Configure Apple signing/provisioning/notarization or TestFlight only with valid maintainer credentials.
- [ ] Do not publish v1.0.0 until the [stable release gate](v1.0.0-release-gate.md) has evidence for every mandatory item.

## External dependencies

Physical devices, tester participation, Apple/Windows signing credentials and store approvals are release-owner resources. They cannot be fabricated by CI or repository edits. Keep these items open until verified.
