# Copyright (c) 2026 Rayyan Anwar
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
WEB=ROOT/"web"


def test_pwa_manifest_has_installable_app_metadata():
    manifest=json.loads((WEB/"manifest.webmanifest").read_text(encoding="utf-8"))
    assert manifest["name"].startswith("CACE")
    assert manifest["short_name"]=="CACE"
    assert manifest["display"]=="standalone"
    assert manifest["start_url"]=="./"
    assert manifest["scope"]=="./"
    assert manifest["icons"]


def test_pwa_service_worker_caches_local_app_shell_only():
    worker=(WEB/"sw.js").read_text(encoding="utf-8")
    assert 'const CACHE_NAME="cace-pwa-v3"' in worker
    assert '"./index.html"' in worker
    assert '"./privacy.html"' in worker
    assert 'request.method!=="GET"' in worker
    assert 'new URL(request.url).origin!==self.location.origin' in worker


def test_pwa_registration_uses_secure_context():
    html=(WEB/"index.html").read_text(encoding="utf-8")
    script=(WEB/"pwa.js").read_text(encoding="utf-8")
    assert 'rel="manifest"' in html
    assert 'apple-mobile-web-app-capable' in html
    assert 'navigator.serviceWorker.register("./sw.js"' in script
    assert 'location.protocol==="https:"' in script
    assert 'beforeinstallprompt' in script

def test_browser_report_uses_shared_schema_12_and_local_privacy_contract():
    script=(WEB/"app.js").read_text(encoding="utf-8")
    schema=json.loads((ROOT/"reports"/"schema.json").read_text(encoding="utf-8"))
    assert 'schema:"cace.device-report"' in script
    assert 'schema_version:"1.2"' in script
    assert 'uploaded:false' in script
    assert schema["properties"]["platform"]["properties"]["name"]["enum"].count("Web")==1
    assert "device_memory_gb_estimate" in schema["properties"]["device"]["properties"]
