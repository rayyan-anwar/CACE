# Copyright (c) 2026 Rayyan Anwar
"""Read-only, best-effort application package inspection. Never executes installers."""
from __future__ import annotations
import os
import struct
import zipfile
from pathlib import Path
from xml.etree import ElementTree

ANDROID_NS = "{http://schemas.android.com/apk/res/android}"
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

def inspect_apk(path: str | os.PathLike) -> dict:
    """Inspect APK ZIP metadata and text XML manifest; binary AXML is explicitly unsupported."""
    file_path = Path(path)
    result = {"format": "Android APK", "file_name": file_path.name, "file_size_bytes": file_path.stat().st_size,
              "manifest_readable": False, "permissions": [], "abis": [], "package_name": None,
              "min_sdk": None, "target_sdk": None, "notes": []}
    with zipfile.ZipFile(file_path) as archive:
        names = set(archive.namelist())
        if "AndroidManifest.xml" not in names:
            raise ValueError("APK does not contain AndroidManifest.xml")
        result["abis"] = sorted({name.split("/")[1] for name in names
                                  if name.startswith("lib/") and len(name.split("/")) > 2})
        try:
            root = ElementTree.fromstring(archive.read("AndroidManifest.xml"))
        except ElementTree.ParseError:
            result["notes"].append("Binary Android XML manifest: permission and SDK parsing unavailable in this lightweight build.")
            return result
        result["manifest_readable"] = True
        result["package_name"] = root.attrib.get("package")
        sdk = root.find("uses-sdk")
        if sdk is not None:
            result["min_sdk"] = sdk.attrib.get(ANDROID_NS + "minSdkVersion")
            result["target_sdk"] = sdk.attrib.get(ANDROID_NS + "targetSdkVersion")
        result["permissions"] = sorted({node.attrib[ANDROID_NS + "name"]
            for tag in ("uses-permission", "uses-permission-sdk-23", "uses-permission-sdk-m")
            for node in root.findall(tag) if ANDROID_NS + "name" in node.attrib})
        result["permission_notes"] = {p: PERMISSION_RISK[p] for p in result["permissions"] if p in PERMISSION_RISK}
    return result

def inspect_pe(path: str | os.PathLike) -> dict:
    """Read PE header architecture only. Does not execute or extract the installer."""
    file_path = Path(path)
    data = file_path.read_bytes()
    if len(data) < 64 or data[:2] != b"MZ":
        raise ValueError("Not a valid Windows PE executable (MZ header missing).")
    offset = struct.unpack_from("<I", data, 0x3C)[0]
    if offset + 6 > len(data) or data[offset:offset + 4] != b"PE\x00\x00":
        raise ValueError("Invalid or truncated PE header.")
    machine = struct.unpack_from("<H", data, offset + 4)[0]
    return {"format": "Windows PE executable", "file_name": file_path.name,
            "file_size_bytes": len(data), "machine": hex(machine),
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
