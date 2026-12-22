# AppFit package-inspection security review

Copyright (c) 2026 Rayyan Anwar.

## Scope

AppFit performs local, read-only metadata inspection of Android APK and Windows PE files. It does not install, execute, extract, emulate or certify inspected packages. This document records implemented defensive controls and the remaining review boundary. It is not an independent security certification.

## Android APK controls

- Reject APK archives larger than 512 MiB before opening them.
- Reject archives with more than 100,000 ZIP entries.
- Require exactly one `AndroidManifest.xml`; duplicate or missing manifests are rejected.
- Reject encrypted manifests and manifests larger than 8 MiB.
- Read only the manifest stream. Other package entries are not extracted or executed.
- Reject DTD and entity declarations in text XML, including UTF-8 BOM-prefixed manifests.
- Bound Android binary XML string/style counts, chunk counts and attribute counts.
- Validate XML total size, chunk headers/sizes, string-pool offsets, string lengths, attribute offsets/sizes, typed-value sizes and string references before reading.
- Malformed or unsupported manifest data remains unreadable/unknown; it is not silently converted into an empty permission list.

## Windows PE controls

- Read only the 64-byte DOS header and six bytes at the validated PE header offset.
- Require the MZ and PE signatures and verify the header offset is inside the file.
- Report architecture metadata only. Do not load, execute, extract or inspect installer actions.

## Input and report handling

- Requirement comparisons accept finite non-negative numeric values; invalid or non-finite values remain unknown.
- Report hardware labels reject path-like strings and URLs. Reports continue to use a documented allowlist and omit host identifiers and private diagnostic evidence.

## Automated regression coverage

`tests/test_appfit.py` covers text and binary manifests, package metadata, duplicate/missing/oversized manifests, malformed string-pool counts and offsets, excessive ZIP entries, archive-size limits, DTD/entity rejection (including BOM-prefixed XML), PE header validation and unknown requirement values.

`tests/test_reports.py` covers report redaction and path-like hardware labels.

## Coverage-guided fuzzing

- `tools/fuzz_appfit.py` feeds arbitrary byte sequences through the complete read-only APK inspection path, including ZIP metadata and Android manifest parsing.
- `.github/workflows/appfit-fuzz.yml` runs a bounded 10-minute Atheris/libFuzzer campaign on changes to the AppFit parser and fuzz target, can be started manually, and runs weekly.
- Crash reproductions are uploaded as a 30-day workflow artifact when produced.
- A successful campaign is evidence of that bounded run only. It does not replace independent review, longer fuzzing, or physical release validation.

Latest automated test evidence: Python test matrix [run 50590716118](https://github.com/rayyan-anwar/CACE/actions/runs/50590716118) passed on `1b441269060193f22989b6f28d6158a23473bcb0`. The first 10-minute fuzz run [run 50590716028](https://github.com/rayyan-anwar/CACE/actions/runs/50590716028) completed 2,926,462 inputs but reported only two coverage points because its generated seed corpus was not passed to libFuzzer. It is **not counted as meaningful parser-coverage evidence**. The harness now explicitly passes the valid APK seed corpus; a corrected campaign is running after that fix. Neither automated fuzzing nor CI replaces independent security review. See [the release gate](v1.0.0-release-gate.md).

## Residual risks and release requirements

- Python's ZIP implementation parses central-directory metadata before AppFit can enforce its entry-count limit. The 512 MiB archive cap reduces exposure but does not eliminate risks in the underlying ZIP parser.
- The parser has not undergone independent third-party review. Coverage-guided fuzzing is now automated, but the successful bounded campaign must be reviewed and an independent adversarial review is still required before stable release.
- Unsupported Android binary XML structures may remain unreadable; this is preferable to guessing permissions or requirements.
- Metadata inspection is not malware detection, signature verification, installer behavior analysis or a safety verdict.

**Status:** defensive bounds and regression tests implemented; fuzz harness seed-corpus invocation corrected and rerun pending. Independent adversarial review remains a P0 release gate.
