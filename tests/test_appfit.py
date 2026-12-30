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

def test_binary_manifest_parser_reads_package_sdk_and_permissions():
    from core.appfit import _parse_binary_manifest
    strings = ["manifest", "package", "org.example.binary", "uses-sdk", "minSdkVersion",
               "targetSdkVersion", "uses-permission", "name", "android.permission.CAMERA"]
    encoded = bytearray()
    offsets = []
    for value in strings:
        raw = value.encode()
        offsets.append(len(encoded))
        encoded += bytes([len(value), len(raw)]) + raw + b"\0"
    string_header_size = 28
    string_data_start = string_header_size + 4 * len(strings)
    string_chunk_size = string_data_start + len(encoded)
    string_pool = struct.pack("<HHI", 0x0001, string_header_size, string_chunk_size)
    string_pool += struct.pack("<5I", len(strings), 0, 0x100, string_data_start, 0)
    string_pool += struct.pack("<" + "I" * len(offsets), *offsets) + encoded
    def element(name_index, attrs):
        ext = struct.pack("<IIHHHHHH", 0xffffffff, name_index, 20, 20, len(attrs), 0, 0, 0)
        body = b""
        for attr_name, raw_value, typed_value in attrs:
            value_type = 0x10 if raw_value == 0xffffffff else 0x03
            body += struct.pack("<IIIHBBI", 0xffffffff, attr_name, raw_value, 8, 0, value_type, typed_value)
        size = 16 + len(ext) + len(body)
        return struct.pack("<HHI", 0x0102, 16, size) + struct.pack("<II", 0xffffffff, 0xffffffff) + ext + body
    chunks = [element(0, [(1, 2, 2)]),
              element(3, [(4, 0xffffffff, 23), (5, 0xffffffff, 35)]),
              element(6, [(7, 8, 8)])]
    xml_size = 8 + len(string_pool) + sum(map(len, chunks))
    binary = struct.pack("<HHI", 0x0003, 8, xml_size) + string_pool + b"".join(chunks)
    result = _parse_binary_manifest(binary)
    assert result["package_name"] == "org.example.binary"
    assert result["min_sdk"] == "23"
    assert result["target_sdk"] == "35"
    assert result["permissions"] == ["android.permission.CAMERA"]

def test_apk_rejects_oversized_manifest_without_expanding_it(tmp_path):
    path = tmp_path / "large-manifest.apk"
    with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("AndroidManifest.xml", b"x" * (8 * 1024 * 1024 + 1))
    with pytest.raises(ValueError, match="8 MiB inspection limit"):
        inspect_apk(path)


def test_apk_rejects_duplicate_manifests(tmp_path):
    path = tmp_path / "duplicate-manifest.apk"
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr("AndroidManifest.xml", b"<manifest/>")
        archive.writestr("AndroidManifest.xml", b"<manifest/>")
    with pytest.raises(ValueError, match="duplicate"):
        inspect_apk(path)


def test_binary_string_pool_rejects_unbounded_string_count():
    from core.appfit import MAX_AXML_STRINGS, _axml_strings

    data = bytearray(36)
    struct.pack_into("<HHI", data, 0, 0x0001, 28, 36)
    struct.pack_into("<5I", data, 8, MAX_AXML_STRINGS + 1, 0, 0x100, 28, 0)
    with pytest.raises(ValueError, match="string pool"):
        _axml_strings(bytes(data), 0, 28, 36)


def test_binary_string_pool_rejects_out_of_range_string_offsets():
    from core.appfit import _axml_strings

    data = bytearray(36)
    struct.pack_into("<HHI", data, 0, 0x0001, 28, 36)
    struct.pack_into("<5I", data, 8, 1, 0, 0x100, 32, 0)
    struct.pack_into("<I", data, 28, 4)
    with pytest.raises(ValueError, match="string offset"):
        _axml_strings(bytes(data), 0, 28, 36)


def test_apk_rejects_dtd_and_entity_declarations(tmp_path):
    path = tmp_path / "entity.apk"
    manifest = b'<!DOCTYPE manifest [<!ENTITY payload "expanded">]><manifest package="&payload;"/>'
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr("AndroidManifest.xml", manifest)
    with pytest.raises(ValueError, match="DTD and entity"):
        inspect_apk(path)


def test_apk_rejects_excessive_zip_entry_count(tmp_path, monkeypatch):
    import core.appfit as appfit

    path = tmp_path / "many-entries.apk"
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr("AndroidManifest.xml", b"<manifest/>")
        archive.writestr("classes.dex", b"")
        archive.writestr("resources.arsc", b"")
    monkeypatch.setattr(appfit, "MAX_APK_ENTRIES", 2)
    with pytest.raises(ValueError, match="too many ZIP entries"):
        inspect_apk(path)


def test_apk_rejects_excessive_archive_size_before_opening(tmp_path, monkeypatch):
    import core.appfit as appfit

    path = tmp_path / "oversized.apk"
    path.write_bytes(b"not a zip")
    monkeypatch.setattr(appfit, "MAX_APK_BYTES", 4)
    with pytest.raises(ValueError, match="512 MiB inspection limit"):
        inspect_apk(path)


def test_requirement_assessment_keeps_nonfinite_values_unknown():
    result = assess_requirements(
        {"ram_gb": float("nan"), "storage_gb": 1, "cpu_cores": 2},
        {"ram_gb": 8, "storage_gb": float("inf"), "cpu_cores": 4},
    )
    assert [item["status"] for item in result["checks"]] == ["unknown", "unknown", "pass"]
    assert result["status"] == "needs_more_info"


def test_apk_rejects_bom_prefixed_dtd_and_entities(tmp_path):
    path = tmp_path / "bom-entity.apk"
    manifest = b"\xef\xbb\xbf<!DOCTYPE manifest [<!ENTITY payload 'expanded'>]><manifest/>"
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr("AndroidManifest.xml", manifest)
    with pytest.raises(ValueError, match="DTD and entity"):
        inspect_apk(path)


def test_requirement_assessment_handles_extremely_large_integers():
    result = assess_requirements(
        {"ram_gb": 10 ** 1000, "storage_gb": 1, "cpu_cores": 2},
        {"ram_gb": 8, "storage_gb": 10, "cpu_cores": 4},
    )
    assert result["checks"][0]["status"] == "unknown"
    assert result["status"] == "needs_more_info"


def test_apk_rejects_xml_with_non_manifest_root(tmp_path):
    path = tmp_path / "wrong-root.apk"
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr("AndroidManifest.xml", b"<not-a-manifest package='org.demo'/>")
    result = inspect_apk(path)
    assert result["manifest_readable"] is False
    assert result["package_name"] is None
    assert "root element is not <manifest>" in result["notes"][0]


def test_apk_ignores_unknown_native_library_directory_as_abi(tmp_path):
    path = tmp_path / "unknown-abi.apk"
    manifest = b"<manifest package='org.demo'/>"
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr("AndroidManifest.xml", manifest)
        archive.writestr("lib/not-an-android-abi/libdemo.so", b"")
    assert inspect_apk(path)["abis"] == []

