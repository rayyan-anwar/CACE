# Copyright (c) 2026 Rayyan Anwar
import struct
import zipfile
import pytest
from core.appfit import assess_requirements, inspect_apk, inspect_pe

def test_apk_manifest_and_permissions(tmp_path):
    path = tmp_path / "demo.apk"
    manifest = b'''<manifest xmlns:android="http://schemas.android.com/apk/res/android" package="org.demo"><uses-sdk android:minSdkVersion="23" android:targetSdkVersion="35"/><uses-permission android:name="android.permission.CAMERA"/></manifest>'''
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr("AndroidManifest.xml", manifest)
        archive.writestr("lib/arm64-v8a/libdemo.so", b"")
    result = inspect_apk(path)
    assert result["package_name"] == "org.demo"
    assert result["permissions"] == ["android.permission.CAMERA"]
    assert result["abis"] == ["arm64-v8a"]

def test_apk_binary_manifest_is_explicitly_unknown(tmp_path):
    path = tmp_path / "binary.apk"
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr("AndroidManifest.xml", b"binary-axml")
    result = inspect_apk(path)
    assert result["manifest_readable"] is False
    assert result["permissions"] == []

def test_pe_architecture_is_read_without_execution(tmp_path):
    path = tmp_path / "demo.exe"
    data = bytearray(128)
    data[:2] = b"MZ"
    struct.pack_into("<I", data, 0x3C, 64)
    data[64:68] = b"PE\0\0"
    struct.pack_into("<H", data, 68, 0x8664)
    path.write_bytes(data)
    assert inspect_pe(path)["architecture"] == "x64"

def test_requirement_assessment_preserves_unknowns():
    result = assess_requirements({"ram_gb": 8, "storage_gb": 5}, {"ram_gb": 4, "storage_gb": 20})
    assert result["status"] == "insufficient"
    assert result["checks"][0]["status"] == "insufficient"
    assert result["checks"][2]["status"] == "unknown"

def test_invalid_executable_is_rejected(tmp_path):
    path = tmp_path / "bad.exe"
    path.write_bytes(b"not an executable")
    with pytest.raises(ValueError):
        inspect_pe(path)
