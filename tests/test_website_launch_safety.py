from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / "web"


def test_public_website_does_not_claim_stable_release():
    html = (WEB / "index.html").read_text(encoding="utf-8")
    assert "Release status: pre-release." in html
    assert "The current public download is v0.3.0-beta." in html
    assert "CACE v1.0.0 is not yet released." in html
    assert "./privacy.html" in html
    assert "View current downloads" in html
    assert "releases/latest/download/CACE-portable-source.zip\" target=\"_blank\"" not in html


def test_privacy_notice_discloses_local_processing_and_external_font_host():
    html = (WEB / "privacy.html").read_text(encoding="utf-8")
    assert "locally in your browser" in html
    assert "Google Fonts" in html
    assert "GitHub Pages" in html
    assert "issue tracker" in html


def test_privacy_notice_is_included_in_offline_app_shell():
    worker = (WEB / "sw.js").read_text(encoding="utf-8")
    assert 'CACHE_NAME="cace-pwa-v3"' in worker
    assert '"./privacy.html"' in worker
