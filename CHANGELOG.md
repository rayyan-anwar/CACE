# Changelog

All notable user-facing changes to CACE are recorded here. Dates use ISO 8601. This project is currently pre-1.0; entries describe implemented behavior and do not imply stable-release certification.

## Unreleased

### Added
- Cross-platform device report contract, schema 1.2, shared by desktop, browser/PWA and native mobile clients.
- Device Health, GameFit, ModelFit and DriverFit readiness analysis.
- CPU-first device diagnostics and bounded CPU benchmark paths; NVIDIA CUDA and Windows DirectML remain optional acceleration backends.
- Python CLI, browser-installable PWA, and native Android/iOS client source.
- APK and Windows executable metadata inspection without installing or executing inspected packages.
- Portable Windows source ZIP with SHA-256 checksum and unsigned installer packaging.
- Linux and macOS source archives.
- Privacy allowlist for exported device reports and explicit platform capability limitations.
- Bounded AppFit APK archive/binary-XML parsing, DTD/entity rejection and path-like hardware-label redaction with regression coverage.

### Changed
- Product positioning is Compute Analysis & Evaluation, CPU-first and cross-platform, rather than CUDA-first Windows tooling.
- Device-report schema 1.2 is the shared format for new browser and native report exports.
- Unknown or unavailable hardware facts remain unknown rather than being inferred.

### Validation status
- Automated Python 3.11/3.12 test matrix on Windows, macOS and Ubuntu: passing on the recorded CI commits.
- CPU-only safe-model test: passing in CI.
- Android debug build/unit tests and iOS Simulator build: passing in CI.
- Physical-device validation, signed distribution, external beta feedback and stable release certification remain open gates.

## 0.3.0-beta
- Device Intelligence and portable CLI release.
- Portable Windows package and initial release assets.
- See [GitHub release v0.3.0-beta](https://github.com/rayyan-anwar/CACE/releases/tag/v0.3.0-beta).
