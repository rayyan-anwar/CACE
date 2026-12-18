# CACE beta validation checklist

Copyright (c) 2026 Rayyan Anwar.

This checklist separates automated source checks from real-device and release-owner checks. Do not mark a platform validated from source compilation alone.

## Automated checks
- [x] Python test matrix passed on Windows, macOS and Ubuntu with Python 3.11 and 3.12 on commit `a40dcf93eaafd1a6db998ea90e95e4159468cd95`.
- [x] CPU-only safe-model test passed without a CUDA dependency.
- [x] Browser JavaScript syntax and WebGPU timeout tests passed.
- [x] Portable Windows source ZIP built and its SHA-256 verified.
- [x] Unsigned Windows installer built and expected launchers verified.
- [x] Version-overridden Windows installer build for 1.0.0 passed as a packaging check only; it is not a signed or published stable release.
- [x] Linux and macOS source archives built and uploaded as CI artifacts.
- [x] Android debug APK build and Android unit tests passed in CI (run 50224812154).
- [x] iOS Simulator app build passed in CI (run 49946927735).
- [x] Browser, desktop and native report exports are covered by schema 1.2 tests and keep `uploaded=false`.

## CI evidence (2026-12-18)

Latest fully verified main commit at this checkpoint: `4695d4f4c0f6a5d101dda04edb8f497c8f37f5ac`.
- Python test workflow [50224812030](https://github.com/rayyan-anwar/CACE/actions/runs/50224036477) completed successfully: Windows, macOS and Ubuntu on Python 3.11 and 3.12, plus the CPU-only safe-model test. The Windows Python 3.11 job also built and verified the portable ZIP, SHA-256 checksum, launchers and unsigned beta installer, and compiled a version-overridden 1.0.0 installer for packaging validation.
- Cross-platform source packaging workflow [50224811976](https://github.com/rayyan-anwar/CACE/actions/runs/50224036148) completed successfully on Ubuntu and macOS and uploaded both source archives.
- Native Android debug build/unit tests and iOS Simulator build passed on [run 49946927735](https://github.com/rayyan-anwar/CACE/actions/runs/49946927735). These are CI/simulator results, not physical-device validation.
- Browser/PWA deployment passed on its recorded [run 49946894337](https://github.com/rayyan-anwar/CACE/actions/runs/49946894337). The PWA source has not been redeployed by the later documentation-only changes.
- Automated checks do not certify physical hardware, signed distribution, accessibility across devices, or real-world install/uninstall behavior.

## Physical device checks
For every test, record device make/model, OS version, app build/commit, date, tester, outcome and any issue. Do not upload private diagnostic reports without explicit consent.

### Windows
- [ ] Clean user account: portable ZIP extract and first launch.
- [ ] Clean install/uninstall of unsigned installer; record Smart App Control/Defender behavior without disabling protections.
- [ ] CPU-only diagnostics and benchmark on a system with no NVIDIA GPU.
- [ ] Report export opens as valid JSON and contains no hostname, serial number, MAC address or local filesystem path.
- [ ] Low-memory guard, timeout and cancellation behavior.

### macOS and Linux
- [ ] Launch from source archive on a clean supported environment.
- [ ] Device scan handles missing optional OS tools without failing or inventing hardware.
- [ ] CPU benchmark, report export, permissions and shutdown.
- [ ] Verify distribution-specific install instructions and archive checksum.

### Android
- [ ] Install debug APK on at least one physical Android 8+ device and one recent Android device.
- [ ] Device snapshot, bounded CPU benchmark, report sharing and JSON schema inspection.
- [ ] APK picker inspects a user-selected sample but never installs or executes it.
- [ ] Verify no runtime permission prompts, network upload or unexpected background activity.

### iOS/iPadOS
- [ ] Install a signed development build on a physical iPhone and iPad where available.
- [ ] Device snapshot, CPU benchmark, share sheet and JSON schema inspection.
- [ ] Confirm unsupported telemetry remains null/omitted and no diagnostic data is uploaded.
- [ ] Verify app lifecycle, thermal behavior and memory pressure.

## Beta feedback and release
- [ ] Collect feedback from 20–50 external testers with consent.
- [ ] Triage crashes, incorrect readings, accessibility issues and install failures.
- [ ] Resolve all P0/P1 defects and rerun the complete automated matrix.
- [ ] Confirm release version, changelog, checksums and downloadable artifacts.
- [ ] Sign Windows installer only when a valid certificate and timestamping credentials are configured.
- [ ] Sign/notarize Apple distribution only with the maintainer's valid Apple developer credentials.
- [ ] Publish the next beta only after automated checks and release artifacts are verified. Official v1.0.0 remains gated by the separate stable release checklist.

## Current known blockers
Physical-device access, Apple/Windows signing credentials and external tester feedback are release-owner activities. They cannot be truthfully completed by editing repository source or running CI. The v1.0.0 criteria are tracked in [the v1.0.0 release gate](v1.0.0-release-gate.md).
