# Security Policy

## Supported versions
CACE is currently pre-1.0. Security fixes are prioritized for the latest code on the default branch. Previously published beta releases may not receive backported fixes. No response-time SLA is promised for this maintainer-led project.

## Reporting a vulnerability
Please do not publish exploitable details in a public issue. Use GitHub's **Report a vulnerability** action in the repository's Security tab to submit a private advisory. Include:
- affected commit, release or file;
- steps to reproduce and expected impact;
- a proof of concept that does not expose real user data;
- any suggested mitigation.

Do not include passwords, API keys, personal information or private benchmark reports.

## Scope and privacy
CACE is designed for local/browser-side analysis and does not intentionally upload reports. A security report should identify any unexpected network transmission, unsafe file handling, arbitrary code execution, dependency compromise or data exposure.

The maintainer will assess severity and reproducibility, coordinate a fix, add regression coverage, and publish an advisory or release note when appropriate. Do not disable operating-system security controls to install unsigned beta packages.
