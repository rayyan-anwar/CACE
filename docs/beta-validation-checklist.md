# CACE beta validation checklist

Copyright (c) 2026 Rayyan Anwar.

This checklist distinguishes automated checks from physical-device and release-owner validation. Source compilation is not proof of real-device reliability.

## Latest automated CI evidence (2026-12-24)

Current main: `55435e5f344a56408b5ec01d309127c717286973`.

- [x] PR #55 mobile impact-analysis scope and privacy/resource limits merged.
- [x] PR #56 Android APK bounds/compatibility, optional Usage Access and bounded local history merged.
- [x] Corrected seeded 10-minute AppFit coverage-guided fuzz campaign: [run 51058818252](https://github.com/rayyan-anwar/CACE/actions/runs/51058818252). Automated fuzzing does not replace independent adversarial review.
- [x] Python/Android checks passed on previous integration revisions, including prior Android build/unit tests and the Python 3.11/3.12 Windows/Ubuntu jobs.
- [ ] Battery Intelligence integration is in [PR #60](https://github.com/rayyan-anwar/CACE/pull/60), latest head `68006866fcc25828a8a1573173f614a8a8823402`. It includes fixes for Android battery property sentinels and Android report line breaks.
- [ ] Latest-head workflows are pending/queued: [tests 51587103043](https://github.com/rayyan-anwar/CACE/actions/runs/51587103043), [native clients 51587103028](https://github.com/rayyan-anwar/CACE/actions/runs/51587103028), [source packaging 51587102985](https://github.com/rayyan-anwar/CACE/actions/runs/51587102985). Do not count earlier PR runs as validation of this latest commit.
- [ ] Windows portable ZIP/unsigned installer must be rebuilt and verified on the exact beta candidate.
- [x] Device validation template and accessibility review procedure are documented; execution on physical devices and assistive technology remains pending.

CI does not certify physical hardware, signed distribution, accessibility on real assistive technology, or clean-machine install/uninstall behavior.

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
