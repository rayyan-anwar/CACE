from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / "web"


def test_browser_app_has_required_entrypoints():
    assert all((WEB / name).is_file() for name in ("index.html", "styles.css", "app.js"))


def test_browser_app_explains_local_execution_and_privacy():
    html = (WEB / "index.html").read_text(encoding="utf-8")
    js = (WEB / "app.js").read_text(encoding="utf-8")
    assert "Workloads run in your browser" in html
    assert "No data is sent automatically" in html
    assert "runWebGpuBenchmark" in js or "gpuBenchmark" in js
    assert "cpuBenchmark" in js
    assert "issues/new" in js
    assert "local_ai_model_runtime:false" in js
