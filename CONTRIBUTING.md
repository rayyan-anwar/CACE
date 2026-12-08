# Contributing to CACE

Thank you for helping improve CACE. Contributions are welcome from Python, JavaScript, WebGPU, systems, AI/ML, documentation, design and QA contributors.

## Before starting
1. Check existing issues and pull requests to avoid duplicate work.
2. For a substantial change, open an issue first and describe the problem and proposed approach.
3. Keep changes focused. Avoid new dependencies unless they are necessary and justified.

## Development setup
- Python 3.11 or 3.12 is supported for the local dashboard.
- Install dependencies: `python -m pip install -r requirements-cpu.txt`.
- Run tests: `python -m pytest -q`.
- Check browser JavaScript: `node --check web/app.js`.
- Run the browser app locally: `py -m http.server 8000 -d web`, then open `http://localhost:8000`.

Optional AI dependencies are separate: `python -m pip install -r requirements-ai.txt`. NVIDIA hardware is not required for CPU-mode development or tests.

## Pull request expectations
- Explain the user-visible problem and the change.
- Include tests for changed behavior.
- Update README or limitations when behavior or support claims change.
- Do not include API keys, personal data, benchmark logs containing host identifiers, or generated virtual environments.
- Do not claim a GPU backend or hardware compatibility without testing it on the relevant physical device.
- Keep benchmark changes reproducible and report the device, OS, browser/runtime and relevant driver versions.

## Good first contributions
Look for issues labelled `good first issue` or `help wanted`. Documentation corrections, reproducible bug reports, browser compatibility checks and test coverage are useful starting points.

## Attribution
By submitting a contribution, you agree that it may be distributed under the repository's MIT License. Keep third-party notices intact and identify externally sourced code or assets.
