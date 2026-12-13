# Copyright (c) 2026 Rayyan Anwar
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def test_portable_bundle_contains_the_documented_one_click_launcher():
    script = (ROOT / "build_portable.ps1").read_text(encoding="utf-8")
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    assert '"start_cace.bat"' in script
    assert '"start_cace_directml.bat"' in script
    assert '"directml_engine"' in script
    assert '"requirements-directml.txt"' in script
    assert "double-click" in readme and "start_cace.bat" in readme
    assert "start_cace_directml.bat" in readme


def test_windows_setup_and_launcher_agree_on_python_versions():
    setup = (ROOT / "setup_cace.bat").read_text(encoding="utf-8")
    launcher = (ROOT / "start_cace.bat").read_text(encoding="utf-8")
    for version in ("3.12", "3.11"):
        assert f"py -{version}" in setup
        assert f"py -{version}" in launcher
    assert "Python 3.11 or 3.12" in setup


def test_beta_installer_includes_the_one_click_launcher_and_matching_version():
    installer = (ROOT / "installer" / "CACE.iss").read_text(encoding="utf-8")
    workflow = (ROOT / ".github" / "workflows" / "installer.yml").read_text(encoding="utf-8")
    assert '#ifndef AppVersion' in installer
    assert '#define AppVersion "0.5.0-beta"' in installer
    assert '#define AppOutputBaseFilename "CACE-Setup-0.5.0-beta-unsigned"' in installer
    assert r'"..\start_cace.bat"' in installer
    assert r'"..\start_cace_directml.bat"' in installer
    assert r'"..\directml_engine\*"' in installer
    assert r'"..\requirements-directml.txt"' in installer
    assert r'"{group}\CACE DirectML GPU Dashboard"' in installer
    assert r'Filename: "{app}\start_cace.bat"' in installer
    assert '$tag = if ($env:RELEASE_TAG)' in workflow
    assert '$outputName = "CACE-Setup-$($version -replace' in workflow
    assert '$buildScript = $sourceScript.Replace' in workflow
    assert '& $compiler $buildPath' in workflow
    assert 'dist/$outputName.exe' in workflow
    assert "Python 3.11 or 3.12" in installer



def test_portable_zip_is_the_primary_free_windows_download():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    website = (ROOT / "web" / "index.html").read_text(encoding="utf-8")
    portable = "CACE-portable-source.zip"
    assert portable in readme
    assert portable in website
    assert "Do not disable Smart App Control or antivirus" in readme
    assert "The optional Setup.exe may be unsigned" in website


def test_readme_launcher_heading_uses_real_markdown_newlines():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    assert "### Desktop launchers and Windows security\\n\\n" not in readme
