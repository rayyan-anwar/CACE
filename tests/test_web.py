# Copyright (c) 2026 Rayyan Anwar
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / "web"


class PageAudit(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = []
        self.fragments = []
        self.local_assets = []
        self.labels = []
        self.controls = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if attrs.get("id"):
            self.ids.append(attrs["id"])
        if tag == "a" and attrs.get("href", "").startswith("#"):
            self.fragments.append(attrs["href"][1:])
        if tag in {"script", "link"}:
            path = attrs.get("src") if tag == "script" else attrs.get("href")
            rel = attrs.get("rel", "")
            if path and not path.startswith(("http://", "https://", "//", "#", "data:")):
                if tag == "script" or "stylesheet" in rel or path.endswith(".svg"):
                    self.local_assets.append(path)
        if tag == "label" and attrs.get("for"):
            self.labels.append(attrs["for"])
        if tag in {"select", "textarea"} and attrs.get("id"):
            self.controls.append(attrs["id"])


def audit_page():
    parser = PageAudit()
    parser.feed((WEB / "index.html").read_text(encoding="utf-8"))
    return parser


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


def test_release_download_is_prominent_and_source_repository_is_linked():
    html = (WEB / "index.html").read_text(encoding="utf-8")
    releases = "https://github.com/rayyan-anwar/CACE/releases"
    assert html.count(releases) >= 3
    assert "Release status: pre-release" in html
    assert "View current downloads" in html
    assert "CACE-portable-source.zip" in html
    assert "View all downloads" in html
    assert "Browse repository" in html


def test_website_has_responsive_navigation_and_accessibility_basics():
    html = (WEB / "index.html").read_text(encoding="utf-8")
    css = (WEB / "styles.css").read_text(encoding="utf-8")
    js = (WEB / "app.js").read_text(encoding="utf-8")
    assert 'name="viewport"' in html
    assert 'aria-expanded="false"' in html
    assert "aria-controls=" in html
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


def test_internal_page_links_and_local_assets_resolve():
    page = audit_page()
    assert len(page.ids) == len(set(page.ids)), "Duplicate HTML id found"
    assert set(page.fragments) <= set(page.ids), "Broken in-page anchor found"
    for asset in page.local_assets:
        assert (WEB / asset.removeprefix("./")).is_file(), f"Missing local asset: {asset}"


def test_visible_form_controls_have_associated_labels():
    page = audit_page()
    assert set(page.controls) <= set(page.labels), "A visible form control is missing an explicit label"
