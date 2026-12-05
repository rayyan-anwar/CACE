from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / "web"


def test_browser_app_has_required_entrypoints():
    assert all((WEB / name).is_file() for name in ("index.html", "styles.css", "app.js"))


def test_browser_app_explains_local_execution_and_privacy():
    html = (WEB / "index.html").read_text(encoding="utf-8")
    js = (WEB / "app.js").read_text(encoding="utf-8")
    assert "Workloads run in your browser" in html or "Runs on your device" in html
    assert "No data is sent automatically" in html or "No data is sent automatically" in js
    assert "runWebGpuBenchmark" in js or "gpuBenchmark" in js
    assert "cpuBenchmark" in js
    assert "issues/new" in js
    assert "local_ai_model_runtime:false" in js


def test_source_download_is_prominent_and_points_to_repository_archive():
    html = (WEB / "index.html").read_text(encoding="utf-8")
    archive = "https://github.com/rayyan-anwar/CACE/archive/refs/heads/main.zip"
    assert html.count(archive) >= 3
    assert "Download source code" in html
    assert "Browse repository" in html


def test_website_has_responsive_navigation_and_accessibility_basics():
    html = (WEB / "index.html").read_text(encoding="utf-8")
    css = (WEB / "styles.css").read_text(encoding="utf-8")
    js = (WEB / "app.js").read_text(encoding="utf-8")
    assert 'name="viewport"' in html
    assert "menu-toggle" in html and "aria-expanded" in html
    assert "@media(max-width:760px)" in css
    assert "prefers-reduced-motion" in css
    assert "Skip to content" in html
    assert "siteNav.classList.toggle" in js


def test_public_facing_blue_theme_and_beginner_guide():
    html = (WEB / "index.html").read_text(encoding="utf-8")
    css = (WEB / "premium.css").read_text(encoding="utf-8")
    assert "premium.css" in html
    assert "Three simple steps. No setup." in html
    assert "No account, installation or technical experience needed." in html
    assert "--blue:#2563eb" in css
    assert "prefers-reduced-motion" in css
