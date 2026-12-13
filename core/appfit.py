# Copyright (c) 2026 Rayyan Anwar
"""Read-only, best-effort application package inspection. Never executes installers."""
from __future__ import annotations
import os
import struct
import zipfile
from pathlib import Path
from xml.etree import ElementTree

ANDROID_NS = "{http://schemas.android.com/apk/res/android}"
MAX_MANIFEST_BYTES = 8 * 1024 * 1024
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

def _axml_strings(data: bytes, offset: int, header_size: int, chunk_size: int) -> list[str]:
    import struct
    string_count, style_count, flags, strings_start, _ = struct.unpack_from("<5I", data, offset + 8)
    utf8 = bool(flags & 0x100)
    strings = []
    def length8(pos):
        first = data[pos]
        return (first, pos + 1) if first < 0x80 else (((first & 0x7f) << 8) | data[pos + 1], pos + 2)
    def length16(pos):
        first = struct.unpack_from("<H", data, pos)[0]
        return (first, pos + 2) if first < 0x8000 else (((first & 0x7fff) << 16) | struct.unpack_from("<H", data, pos + 2)[0], pos + 4)
    for index in range(string_count):
        relative = struct.unpack_from("<I", data, offset + header_size + index * 4)[0]
        pos = offset + strings_start + relative
        if utf8:
            _, pos = length8(pos)
            length, pos = length8(pos)
            strings.append(data[pos:pos + length].decode("utf-8", "replace"))
        else:
            length, pos = length16(pos)
            strings.append(data[pos:pos + length * 2].decode("utf-16le", "replace"))
    return strings

def _parse_binary_manifest(data: bytes) -> dict:
    import struct
    if len(data) < 8 or struct.unpack_from("<H", data)[0] != 0x0003:
        raise ValueError("Unsupported Android manifest encoding")
    total_size = struct.unpack_from("<I", data, 4)[0]
    if total_size > len(data) or total_size < 8:
        raise ValueError("Invalid Android binary XML size")
    strings, permissions, package_name, min_sdk, target_sdk = [], set(), None, None, None
    offset = struct.unpack_from("<H", data, 2)[0]
    while offset + 8 <= total_size:
        chunk_type, header_size, chunk_size = struct.unpack_from("<HHI", data, offset)
        if chunk_size < header_size or offset + chunk_size > total_size:
            raise ValueError("Malformed Android binary XML chunk")
        if chunk_type == 0x0001:
            strings = _axml_strings(data, offset, header_size, chunk_size)
        elif chunk_type == 0x0102 and strings:
            name_idx = struct.unpack_from("<I", data, offset + 20)[0]
            name = strings[name_idx] if name_idx < len(strings) else ""
            attr_start, attr_size, attr_count = struct.unpack_from("<HHH", data, offset + 24)
            if attr_size < 20:
                raise ValueError("Malformed Android manifest attribute")
            for index in range(attr_count):
                pos = offset + 16 + attr_start + index * attr_size
                ns_idx, attr_name_idx, raw_idx = struct.unpack_from("<III", data, pos)
                value_size, _, value_type, value_data = struct.unpack_from("<HBBI", data, pos + 12)
                attr_name = strings[attr_name_idx] if attr_name_idx < len(strings) else ""
                raw = strings[raw_idx] if raw_idx != 0xffffffff and raw_idx < len(strings) else None
                value = raw if raw is not None else (str(value_data) if value_type in (0x10, 0x11) else None)
                if name == "manifest" and attr_name == "package":
                    package_name = value
                elif name == "uses-sdk" and attr_name in ("minSdkVersion", "targetSdkVersion"):
                    if attr_name == "minSdkVersion": min_sdk = value
                    else: target_sdk = value
                elif name in ("uses-permission", "uses-permission-sdk-23", "uses-permission-sdk-m") and attr_name == "name":
                    if value: permissions.add(value)
        offset += chunk_size
    return {"package_name": package_name, "min_sdk": min_sdk, "target_sdk": target_sdk, "permissions": sorted(permissions)}

def inspect_apk(path: str | os.PathLike) -> dict:
    """Inspect APK metadata and decode both text and Android binary XML manifests."""
    file_path = Path(path)
    result = {"format": "Android APK", "file_name": file_path.name, "file_size_bytes": file_path.stat().st_size,
              "manifest_readable": False, "permissions": [], "abis": [], "package_name": None,
              "min_sdk": None, "target_sdk": None, "notes": []}
    with zipfile.ZipFile(file_path) as archive:
        names = set(archive.namelist())
        manifest_entries = [item for item in archive.infolist() if item.filename == "AndroidManifest.xml"]
        if not manifest_entries:
            raise ValueError("APK does not contain AndroidManifest.xml")
        if len(manifest_entries) != 1:
            raise ValueError("APK contains duplicate AndroidManifest.xml entries")
        result["abis"] = sorted({name.split("/")[1] for name in names
                                  if name.startswith("lib/") and len(name.split("/")) > 2})
        manifest_info = manifest_entries[0]
        if manifest_info.file_size > MAX_MANIFEST_BYTES:
            raise ValueError("AndroidManifest.xml exceeds the 8 MiB inspection limit")
        with archive.open(manifest_info) as stream:
            manifest = stream.read(MAX_MANIFEST_BYTES + 1)
        if len(manifest) > MAX_MANIFEST_BYTES:
            raise ValueError("AndroidManifest.xml exceeds the 8 MiB inspection limit")
        try:
            root = ElementTree.fromstring(manifest)
            result["package_name"] = root.attrib.get("package")
            sdk = root.find("uses-sdk")
            if sdk is not None:
                result["min_sdk"] = sdk.attrib.get(ANDROID_NS + "minSdkVersion")
                result["target_sdk"] = sdk.attrib.get(ANDROID_NS + "targetSdkVersion")
            result["permissions"] = sorted({node.attrib[ANDROID_NS + "name"]
                for tag in ("uses-permission", "uses-permission-sdk-23", "uses-permission-sdk-m")
                for node in root.findall(tag) if ANDROID_NS + "name" in node.attrib})
        except ElementTree.ParseError:
            try:
                parsed = _parse_binary_manifest(manifest)
                result.update(parsed)
            except (ValueError, IndexError, struct.error) as exc:
                result["notes"].append(f"Manifest could not be decoded: {exc}")
                return result
        result["manifest_readable"] = True
        result["permission_notes"] = {
            permission: PERMISSION_RISK.get(permission, "Declared permission; review its Android protection level and publisher explanation.")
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
    return {"format": "Windows PE executable", "file_name": file_path.name,
            "file_size_bytes": file_size, "machine": hex(machine),
            "architecture": {0x014C: "x86", 0x8664: "x64", 0xAA64: "ARM64"}.get(machine, "Unknown"),
            "notes": ["PE metadata only. Runtime dependencies, installer actions and permissions are not inferred."]}

def assess_requirements(requirements: dict, device: dict) -> dict:
    """Compare publisher/user-supplied requirements with measured device facts."""
    checks = []
    for key, label in (("ram_gb", "RAM"), ("storage_gb", "Free storage"), ("cpu_cores", "Logical CPU cores")):
        required, available = requirements.get(key), device.get(key)
        status = "unknown" if required is None or available is None else ("pass" if available >= required else "insufficient")
        checks.append({"item": label, "status": status, "required": required, "available": available})
    known = [item for item in checks if item["status"] != "unknown"]
    insufficient = any(item["status"] == "insufficient" for item in checks)
    return {"checks": checks, "status": "insufficient" if insufficient else ("needs_more_info" if len(known) < len(checks) else "meets_declared_requirements"),
            "score": round(100 * sum(x["status"] == "pass" for x in known) / len(known)) if known else None,
            "disclaimer": "This compares declared requirements only. It cannot guarantee smooth performance or application safety."}
