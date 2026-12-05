# CACE | Compute Analysis & Evaluation

CACE is an open-source, browser-first computing analysis platform. Users inspect browser-exposed device capabilities, run CPU and optional WebGPU workloads locally, download benchmark reports, and voluntarily submit feedback.

**Website:** https://rayyan-anwar.github.io/CACE/

## Download the source code

- **[Download the complete repository as ZIP](https://github.com/rayyan-anwar/CACE/archive/refs/heads/main.zip)**
- [Browse the source on GitHub](https://github.com/rayyan-anwar/CACE)

The ZIP link downloads a snapshot of the complete `main` branch. No account or software installation is required to download it.

## Use CACE in three steps

1. Open the [CACE website](https://rayyan-anwar.github.io/CACE/) on a laptop, desktop or supported mobile browser.
2. Press **Analyze device**. The page also performs this check automatically when it opens.
3. Choose **Light** for a quick run or **Standard** for a longer run, press **Run benchmark**, then select **Download report** to save your results.

No account, payment, app installation or coding knowledge is needed for the browser-based checks. The CPU test is the basic path; WebGPU is optional and depends on browser and device support.

## Available now
- Responsive desktop, tablet and mobile website.
- Browser capability profile using privacy-respecting APIs.
- CPU vector-add benchmark executed in a Web Worker.
- Optional GPU vector-add benchmark using WebGPU when a compatible adapter is available.
- Median, best and worst execution time, throughput and correctness checksum.
- Downloadable JSON benchmark report.
- Feedback flow opens a prefilled GitHub issue for the user to review and submit.
- No account, backend or paid compute required.

## Honest limitations
- A browser cannot directly execute CUDA. WebGPU is a separate browser compute API.
- Exact CPU model, physical core count, VRAM and GPU temperature are not consistently exposed to websites. CACE reports only available information.
- WebGPU depends on browser, OS, driver and secure context (HTTPS or localhost).
- CACE does not currently host AI models, provide cloud GPU compute, or run a local AI model. No GPU is required for the browser CPU benchmark.
- Browser benchmarks are indicative, not laboratory-grade. Background load, throttling, thermal state and power settings affect results.

## Run locally
No build tools or package installation are needed:
```powershell
py -m http.server 8000 -d web
```
Visit http://localhost:8000. WebGPU generally requires HTTPS or localhost.

## GitHub Pages
The workflow at `.github/workflows/deploy-pages.yml` publishes `web/` on pushes to `main`. In repository **Settings → Pages**, set **Build and deployment → Source** to **GitHub Actions** if it is not already selected. GitHub Pages is static hosting; no server or paid GPU is required.

## Privacy
- Analysis and benchmarks run in the visitor's browser.
- No analytics, cookies, account system, telemetry endpoint or automatic upload is included.
- Users can download reports locally.
- Feedback opens a prefilled GitHub issue. The user reviews and submits it themselves.
- Reports may include browser/platform details and benchmark measurements. Review issue contents before submitting.

## Existing Python/CUDA prototype
The original local Streamlit/PyTorch prototype remains as an engineering reference and optional local runner. It is not required by the website. Its CUDA path requires compatible NVIDIA hardware, driver and CUDA-enabled PyTorch.

## Development checks
```powershell
python -m pip install -r requirements-cpu.txt
python -m pytest -q
node --check web/app.js
```
Tests validate the Python prototype and browser app's static integration contract. They do not simulate a physical GPU or replace testing on real WebGPU devices.

## Roadmap
1. Browser CPU/WebGPU capability and benchmark workflows.
2. Opt-in compatibility reports and a transparent hardware/workload dataset.
3. Signed optional local runner for detailed CPU/NVIDIA CUDA diagnostics.
4. Hosted AI model/API integrations only when funding, privacy, security and usage-cost controls are ready.

## License
MIT. See [LICENSE](LICENSE).
