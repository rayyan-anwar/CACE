# CACE beta validation checklist

Copyright (c) 2026 Rayyan Anwar.

This checklist separates automated source checks from real-device and release-owner checks. Do not mark a platform validated from source compilation alone.

## Automated checks
- [x] Python test matrix passed on Windows, macOS and Ubuntu with Python 3.11 and 3.12 on commit `0a72ea70`; a newer run for the current main commit is still pending and is not counted as green.
- [x] CPU-only safe-model test passes without a CUDA dependency.
- [x] Browser JavaScript syntax and WebGPU timeout tests pass.
- [x] Portable Windows source ZIP builds and its SHA-256 matches.
- [x] Unsigned Windows installer builds and contains the expected launchers.
- [x] Android debug APK builds and Android unit tests pass.
- [x] iOS Simulator app builds and is packaged.
- [x] Browser, desktop and native report exports satisfy schema 1.2 and keep `uploaded=false`.

## CI evidence (2026-12-18)

Latest verified main commit before this documentation refresh: `ca62d43fd4642277234ccb5bc150f6a83359d2c5`.
- Python test workflow [50069632313](https://github.com/rayyan-anwar/CACE/actions/runs/50069632313) completed successfully: Windows, macOS and Ubuntu on Python 3.11 and 3.12, plus the CPU-only safe-model test. The Windows Python 3.11 job also built and verified the portable ZIP, SHA-256 checksum, launchers and unsigned beta installer.
- Cross-platform source packaging workflow [50069632130](https://github.com/rayyan-anwar/CACE/actions/runs/50069632130) completed successfully on Ubuntu and macOS and uploaded both source archives.
- Android debug build/unit tests and iOS Simulator build passed on the earlier recorded run [49946927735](https://github.com/rayyan-anwar/CACE/actions/runs/49946927735); this is simulator/CI evidence, not physical-device validation.
- Browser/PWA deployment passed on its recorded run [49946894337](https://github.com/rayyan-anwar/CACE/actions/runs/49946894337).
- These successful workflows establish automated source validation for their respective commits. They do not certify physical hardware, signed distribution or real-world install/uninstall behavior.
- Do not publish v0.5.0-beta until release-owner validation and release asset/checksum review are complete. Keep v1.0.0 blocked until broader compatibility evidence exists.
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
- [ ] Publish v0.5.0-beta only after automated checks and release artifacts are verified. Keep v1.0.0 blocked until broader compatibility evidence exists.

## Current known blockers
Physical-device access, Apple/Windows signing credentials and external tester feedback are release-owner activities. They cannot be truthfully completed by editing repository source or running CI.
