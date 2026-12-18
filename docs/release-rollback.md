# CACE release rollback procedure

Copyright (c) 2026 Rayyan Anwar.

## When to withdraw or supersede a release

Initiate rollback when a release causes data exposure, unsafe behavior, repeatable installation failure, widespread crashes, materially incorrect hardware reports, broken startup, or a critical dependency/security issue.

## Immediate response

1. Stop promoting the affected release and update the GitHub release description with a clear withdrawal notice.
2. Disable or replace website download links that point to the affected artifact. Keep the versioned release URL available only with an explicit warning when removal would break traceability.
3. Publish an issue describing affected versions, platforms, severity, known impact and safe workarounds. Do not include private user reports.
4. Preserve the original tag, source commit, CI logs, artifact hashes and incident timeline for auditability.
5. Reproduce the issue on the affected platform and identify the first known-good commit.

## Recovery

1. Fix the defect on the default branch and add a regression test.
2. Run the full Python OS/version matrix, browser checks, native build checks and platform packaging.
3. Build a new immutable patch tag from the verified commit. Never move or overwrite an existing published tag.
4. Rebuild artifacts, generate SHA-256 checksums and dependency inventory, and sign applicable binaries.
5. Test the exact replacement artifacts on affected platforms.
6. Publish a replacement release with a clear supersedes/withdraws notice and update the website links.
7. Monitor new issues and close the incident only after the replacement is verified.

## Data and privacy incidents

If diagnostic data exposure is suspected, disable the affected collection/export path first, preserve minimum necessary evidence, assess scope, and publish an accurate notice. Never ask users to post unredacted diagnostic reports, tokens or personal identifiers in public issues.

## Release owner

The project maintainer is responsible for release withdrawal, replacement approval and public communication.
