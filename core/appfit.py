# Copyright (c) 2026 Rayyan Anwar
"""Read-only, bounded application package inspection. Never executes installers."""
from __future__ import annotations

import math
import os
import struct
import zipfile
from pathlib import Path
from xml.etree import ElementTree

ANDROID_NS = "{http://schemas.android.com/apk/res/android}"
MAX_APK_BYTES = 512 * 1024 * 1024
MAX_APK_ENTRIES = 100_000
MAX_MANIFEST_BYTES = 8 * 1024 * 1024
MAX_AXML_STRINGS = 100_000
MAX_AXML_CHUNKS = 100_000
MAX_AXML_ATTRIBUTES = 100_000
ANDROID_ABIS = {"armeabi", "armeabi-v7a", "arm64-v8a", "x86", "x86_64", "mips", "mips64"}

PERMISSION_RISK = {
    "android.permission.CAMERA": "Camera access",
    "android.permission.RECORD_AUDIO": "Microphone access",
    "android.permission.ACCESS_FINE_LOCATION": "Precise location",
    "android.permission.ACCESS_COARSE_LOCATION": "Approximate location",
    "android.permission.READ_CONTACTS": "Read contacts",
    "android.permission.WRITE_CONTACTS": "Modify contacts",
    "android.permission.READ_SMS": "Read SMS",
    "android.permission.SEND_SMS": "Send SMS",
    "android.permission.READ_CALL_LOG": "Read call history",
    "android.permission.READ_EXTERNAL_STORAGE": "Read shared storage",
    "android.permission.MANAGE_EXTERNAL_STORAGE": "Broad file access",
}


def _require_range(data: bytes, start: int, size: int, end: int | None = None) -> None:
    """Reject negative, overflowing or out-of-buffer reads before unpacking."""
    limit = len(data) if end is None else min(len(data), end)
    if start < 0 or size < 0 or start > limit or size > limit - start:
        raise ValueError("Malformed Android binary XML: field extends beyond its chunk")


def _axml_strings(data: bytes, offset: int, header_size: int, chunk_size: int) -> list[str]:
    """Decode a bounded Android ResStringPool chunk."""
    chunk_end = offset + chunk_size
    if header_size < 28 or chunk_size < header_size:
        raise ValueError("Malformed Android string-pool header")
    _require_range(data, offset, chunk_size)
    _require_range(data, offset + 8, 20, chunk_end)
    string_count, style_count, flags, strings_start, _ = struct.unpack_from("<5I", data, offset + 8)
    if string_count > MAX_AXML_STRINGS or style_count > MAX_AXML_STRINGS:
        raise ValueError("Android string pool exceeds the inspection limit")
    table_bytes = (string_count + style_count) * 4
    table_start = offset + header_size
    _require_range(data, table_start, table_bytes, chunk_end)
    if strings_start < header_size + table_bytes or strings_start > chunk_size:
        raise ValueError("Invalid Android string-pool data offset")

    utf8 = bool(flags & 0x100)
    strings: list[str] = []
    string_data_start = offset + strings_start

    def length8(pos: int) -> tuple[int, int]:
        _require_range(data, pos, 1, chunk_end)
        first = data[pos]
        if first < 0x80:
            return first, pos + 1
        _require_range(data, pos, 2, chunk_end)
        return ((first & 0x7F) << 8) | data[pos + 1], pos + 2

    def length16(pos: int) -> tuple[int, int]:
        _require_range(data, pos, 2, chunk_end)
        first = struct.unpack_from("<H", data, pos)[0]
        if first < 0x8000:
            return first, pos + 2
        _require_range(data, pos, 4, chunk_end)
        second = struct.unpack_from("<H", data, pos + 2)[0]
        return ((first & 0x7FFF) << 16) | second, pos + 4

    for index in range(string_count):
        relative = struct.unpack_from("<I", data, table_start + index * 4)[0]
        if relative >= chunk_size - strings_start:
            raise ValueError("Android string offset is outside the string pool")
        pos = string_data_start + relative
        if utf8:
            _, pos = length8(pos)  # UTF-16 character count
            byte_length, pos = length8(pos)
            _require_range(data, pos, byte_length, chunk_end)
            strings.append(data[pos:pos + byte_length].decode("utf-8", "replace"))
        else:
            char_length, pos = length16(pos)
            byte_length = char_length * 2
            _require_range(data, pos, byte_length, chunk_end)
            strings.append(data[pos:pos + byte_length].decode("utf-16le", "replace"))
    return strings


def _parse_binary_manifest(data: bytes) -> dict:
    """Parse the small metadata subset needed from Android binary XML safely."""
    if len(data) > MAX_MANIFEST_BYTES:
        raise ValueError("AndroidManifest.xml exceeds the 8 MiB inspection limit")
    _require_range(data, 0, 8)
    xml_type, xml_header_size, total_size = struct.unpack_from("<HHI", data, 0)
    if xml_type != 0x0003 or xml_header_size < 8 or total_size < xml_header_size or total_size != len(data):
        raise ValueError("Unsupported or malformed Android binary XML header")

    strings: list[str] | None = None
    permissions: set[str] = set()
    package_name = min_sdk = target_sdk = None
    saw_manifest = False
    saw_root_element = False
    offset = xml_header_size
    chunk_count = 0

    def string_at(index: int, field: str) -> str:
        if strings is None or index >= len(strings):
            raise ValueError(f"Invalid Android string reference for {field}")
        return strings[index]

    while offset < total_size:
        chunk_count += 1
        if chunk_count > MAX_AXML_CHUNKS:
            raise ValueError("Android binary XML has too many chunks")
        _require_range(data, offset, 8, total_size)
        chunk_type, header_size, chunk_size = struct.unpack_from("<HHI", data, offset)
        if header_size < 8 or chunk_size < header_size or chunk_size > total_size - offset:
            raise ValueError("Malformed Android binary XML chunk")
        chunk_end = offset + chunk_size

        if chunk_type == 0x0001:  # RES_STRING_POOL_TYPE
            if strings is not None:
                raise ValueError("Duplicate Android string pool")
            strings = _axml_strings(data, offset, header_size, chunk_size)

        elif chunk_type == 0x0102:  # RES_XML_START_ELEMENT_TYPE
            if strings is None:
                raise ValueError("Android start-element chunk precedes string pool")
            if header_size < 16 or chunk_size < 36:
                raise ValueError("Truncated Android start-element chunk")
            _require_range(data, offset + 16, 20, chunk_end)
            name_index = struct.unpack_from("<I", data, offset + 20)[0]
            element_name = string_at(name_index, "element name")
            if not saw_root_element:
                saw_root_element = True
                if element_name != "manifest":
                    raise ValueError("Android binary XML root element is not manifest")
            if element_name == "manifest":
                saw_manifest = True
            attr_start, attr_size, attr_count = struct.unpack_from("<HHH", data, offset + 24)
            if attr_size < 20 or attr_count > MAX_AXML_ATTRIBUTES or attr_start < 20:
                raise ValueError("Invalid Android manifest attribute table")
            attrs_start = offset + 16 + attr_start
            _require_range(data, attrs_start, attr_count * attr_size, chunk_end)

            for index in range(attr_count):
                pos = attrs_start + index * attr_size
                _require_range(data, pos, 20, chunk_end)
                ns_index, attr_name_index, raw_index = struct.unpack_from("<III", data, pos)
                value_size, _, value_type, value_data = struct.unpack_from("<HBBI", data, pos + 12)
                if value_size < 8 or value_size > attr_size - 12:
                    raise ValueError("Malformed Android typed attribute value")
                if ns_index != 0xFFFFFFFF:
                    string_at(ns_index, "attribute namespace")
                attr_name = string_at(attr_name_index, "attribute name")
                raw_value = None if raw_index == 0xFFFFFFFF else string_at(raw_index, "attribute value")
                if raw_value is not None:
                    value = raw_value
                elif value_type == 0x03:
                    value = string_at(value_data, "typed string value")
                elif value_type in (0x10, 0x11):
                    value = str(value_data)
                else:
                    value = None

                if element_name == "manifest" and attr_name == "package":
                    package_name = value
                elif element_name == "uses-sdk" and attr_name in ("minSdkVersion", "targetSdkVersion"):
                    if attr_name == "minSdkVersion":
                        min_sdk = value
                    else:
                        target_sdk = value
                elif element_name in ("uses-permission", "uses-permission-sdk-23", "uses-permission-sdk-m") and attr_name == "name":
                    if value:
                        permissions.add(value)

        offset = chunk_end

    if offset != total_size:
        raise ValueError("Android binary XML has trailing malformed data")
    if strings is None or not saw_manifest:
        raise ValueError("Android binary XML does not contain a manifest root")
    return {
        "package_name": package_name,
        "min_sdk": min_sdk,
        "target_sdk": target_sdk,
        "permissions": sorted(permissions),
    }


def inspect_apk(path: str | os.PathLike) -> dict:
    """Inspect bounded APK metadata; never extracts or executes package content."""
    file_path = Path(path)
    file_size = file_path.stat().st_size
    if file_size > MAX_APK_BYTES:
        raise ValueError("APK exceeds the 512 MiB inspection limit")

    result = {
        "format": "Android APK",
        "file_name": file_path.name,
        "file_size_bytes": file_size,
        "manifest_readable": False,
        "permissions": [],
        "abis": [],
        "package_name": None,
        "min_sdk": None,
        "target_sdk": None,
        "notes": [],
    }
    with zipfile.ZipFile(file_path) as archive:
        entries = archive.infolist()
        if len(entries) > MAX_APK_ENTRIES:
            raise ValueError("APK contains too many ZIP entries for safe inspection")
        manifest_entries = [item for item in entries if item.filename == "AndroidManifest.xml"]
        if not manifest_entries:
            raise ValueError("APK does not contain AndroidManifest.xml")
        if len(manifest_entries) != 1:
            raise ValueError("APK contains duplicate AndroidManifest.xml entries")

        result["abis"] = sorted({
            parts[1] for item in entries
            if (parts := item.filename.split("/")) and len(parts) > 2
            and parts[0] == "lib" and parts[1] in ANDROID_ABIS
        })
        manifest_info = manifest_entries[0]
        if manifest_info.file_size > MAX_MANIFEST_BYTES:
            raise ValueError("AndroidManifest.xml exceeds the 8 MiB inspection limit")
        if manifest_info.flag_bits & 0x1:
            raise ValueError("Encrypted AndroidManifest.xml cannot be inspected")
        with archive.open(manifest_info) as stream:
            manifest = stream.read(MAX_MANIFEST_BYTES + 1)
        if len(manifest) > MAX_MANIFEST_BYTES:
            raise ValueError("AndroidManifest.xml exceeds the 8 MiB inspection limit")

        # Android manifests do not need DTDs or entity declarations. Reject them
        # instead of allowing untrusted XML entity expansion during parsing.
        is_text_xml = manifest.lstrip(b"\xef\xbb\xbf \t\r\n").startswith(b"<")
        if is_text_xml and (b"<!DOCTYPE" in manifest.upper() or b"<!ENTITY" in manifest.upper()):
            raise ValueError("DTD and entity declarations are not supported in Android manifests")

        try:
            root = ElementTree.fromstring(manifest)
            if root.tag != "manifest":
                result["notes"].append("Manifest root element is not <manifest>.")
                return result
            result["package_name"] = root.attrib.get("package")
            sdk = root.find("uses-sdk")
            if sdk is not None:
                result["min_sdk"] = sdk.attrib.get(ANDROID_NS + "minSdkVersion")
                result["target_sdk"] = sdk.attrib.get(ANDROID_NS + "targetSdkVersion")
            result["permissions"] = sorted({
                node.attrib[ANDROID_NS + "name"]
                for tag in ("uses-permission", "uses-permission-sdk-23", "uses-permission-sdk-m")
                for node in root.findall(tag)
                if ANDROID_NS + "name" in node.attrib
            })
        except ElementTree.ParseError:
            try:
                result.update(_parse_binary_manifest(manifest))
            except (ValueError, IndexError, struct.error) as exc:
                result["notes"].append(f"Manifest could not be decoded: {exc}")
                return result

        result["manifest_readable"] = True
        result["permission_notes"] = {
            permission: PERMISSION_RISK.get(
                permission,
                "Declared permission; review its Android protection level and publisher explanation.",
            )
            for permission in result["permissions"]
        }
    return result


def inspect_pe(path: str | os.PathLike) -> dict:
    """Read PE header architecture only. Does not execute or extract the installer."""
    file_path = Path(path)
    file_size = file_path.stat().st_size
    with file_path.open("rb") as executable:
        dos_header = executable.read(64)
        if len(dos_header) < 64 or dos_header[:2] != b"MZ":
            raise ValueError("Not a valid Windows PE executable (MZ header missing).")
        offset = struct.unpack_from("<I", dos_header, 0x3C)[0]
        if offset < 64 or offset + 6 > file_size:
            raise ValueError("Invalid or truncated PE header.")
        executable.seek(offset)
        pe_header = executable.read(6)
    if len(pe_header) != 6 or pe_header[:4] != b"PE\x00\x00":
        raise ValueError("Invalid or truncated PE header.")
    machine = struct.unpack_from("<H", pe_header, 4)[0]
    return {
        "format": "Windows PE executable",
        "file_name": file_path.name,
        "file_size_bytes": file_size,
        "machine": hex(machine),
        "architecture": {0x014C: "x86", 0x8664: "x64", 0xAA64: "ARM64"}.get(machine, "Unknown"),
        "notes": ["PE metadata only. Runtime dependencies, installer actions and permissions are not inferred."],
    }


def _is_finite_nonnegative(value) -> bool:
    if not isinstance(value, (int, float)) or isinstance(value, bool):
        return False
    try:
        return math.isfinite(value) and value >= 0
    except (OverflowError, TypeError, ValueError):
        return False


def assess_requirements(requirements: dict, device: dict) -> dict:
    """Compare publisher/user-supplied requirements with measured device facts."""
    checks = []
    for key, label in (("ram_gb", "RAM"), ("storage_gb", "Free storage"), ("cpu_cores", "Logical CPU cores")):
        required, available = requirements.get(key), device.get(key)
        values_valid = all(
            _is_finite_nonnegative(value)
            for value in (required, available) if value is not None
        )
        if not values_valid:
            status = "unknown"
        else:
            status = "unknown" if required is None or available is None else (
                "pass" if available >= required else "insufficient"
            )
        checks.append({"item": label, "status": status, "required": required, "available": available})
    known = [item for item in checks if item["status"] != "unknown"]
    insufficient = any(item["status"] == "insufficient" for item in checks)
    return {
        "checks": checks,
        "status": "insufficient" if insufficient else (
            "needs_more_info" if len(known) < len(checks) else "meets_declared_requirements"
        ),
        "score": round(100 * sum(item["status"] == "pass" for item in known) / len(known)) if known else None,
        "disclaimer": "This compares declared requirements only. It cannot guarantee smooth performance or application safety.",
    }
