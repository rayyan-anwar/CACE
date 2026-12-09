"""Best-effort cross-platform hardware discovery; never guesses hidden specs."""
# Copyright (c) 2026 Rayyan Anwar
from __future__ import annotations

import platform
import re
import shutil
import subprocess
from dataclasses import asdict, dataclass

import psutil


@dataclass
class HardwareInfo:
    cpu_model: str
    logical_cores: int
    physical_cores: int | None
    ram_total_gb: float
    gpu_name: str | None
    gpu_vendor: str | None
    vram_total_mb: int | None
    driver_version: str | None
    cuda_available: bool
    directml_available: bool
    cuda_runtime: str | None
    torch_version: str | None
    backend: str
    notes: list[str]
    gpu_adapters: list[dict]
    gpu_detection_source: str | None


def _command_output(command: list[str], timeout: int = 5) -> str:
    try:
        result = subprocess.run(command, capture_output=True, text=True, timeout=timeout, check=True)
        return result.stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return ""


def _system_gpus() -> list[str]:
    system = platform.system()
    if system == "Windows":
        output = _command_output(["powershell", "-NoProfile", "-Command",
            "Get-CimInstance Win32_VideoController | ForEach-Object { $_.Name }"])
        return [line.strip() for line in output.splitlines() if line.strip()]
    if system == "Linux":
        output = _command_output(["lspci"])
        return [line.split(": ", 1)[-1].strip() for line in output.splitlines()
                if re.search(r"\b(VGA compatible controller|3D controller|Display controller):", line, re.I)]
    if system == "Darwin":
        output = _command_output(["system_profiler", "SPDisplaysDataType"])
        return re.findall(r"^\s*Chipset Model: (.+)$", output, re.M)
    return []


def _parse_nvidia_smi(output: str) -> list[dict]:
    devices = []
    for line in output.splitlines():
        parts = [part.strip() for part in line.split(",")]
        if len(parts) < 3:
            continue
        try:
            devices.append({"name": parts[0], "vram": int(float(parts[1])), "driver": parts[2]})
        except (TypeError, ValueError):
            continue
    return devices


def _nvidia_smi():
    exe = shutil.which("nvidia-smi")
    if not exe:
        return []
    output = _command_output([exe, "--query-gpu=name,memory.total,driver_version",
                              "--format=csv,noheader,nounits"], timeout=4)
    return _parse_nvidia_smi(output)


def _vendor(name: str | None) -> str | None:
    if not name:
        return None
    value = name.lower()
    for needle, vendor in (("nvidia", "NVIDIA"), ("geforce", "NVIDIA"), ("quadro", "NVIDIA"),
                           ("amd", "AMD"), ("radeon", "AMD"), ("intel", "Intel"), ("apple", "Apple")):
        if needle in value:
            return vendor
    return "Other/Unknown"


def detect_hardware() -> HardwareInfo:
    notes = []
    cpu = platform.processor() or platform.machine() or "Unknown CPU"
    smi_devices = _nvidia_smi()
    gpu_names = _system_gpus()
    for device in smi_devices:
        if device["name"] not in gpu_names:
            gpu_names.append(device["name"])
    gpu_names = list(dict.fromkeys(gpu_names))
    gpu_name = "; ".join(gpu_names) or None
    gpu_vendor = _vendor(gpu_names[0]) if len(gpu_names) == 1 else ("Multiple" if gpu_names else None)
    system = platform.system()
    source = {"Windows": "Windows PowerShell/CIM", "Linux": "lspci", "Darwin": "system_profiler"}.get(system)
    adapters = [{"name": name, "vendor": _vendor(name), "evidence": source or "OS adapter inventory"}
                for name in gpu_names]
    adapters.extend({"name": d["name"], "vendor": "NVIDIA", "evidence": "nvidia-smi"}
                    for d in smi_devices if not any(a["name"] == d["name"] for a in adapters))
    vram = smi_devices[0]["vram"] if smi_devices else None
    driver = smi_devices[0]["driver"] if smi_devices else None
    evidence = [source] if gpu_names and source else []
    if smi_devices:
        evidence.append("nvidia-smi")

    directml_ok = False
    try:
        import torch
        torch_version = str(torch.__version__)
        cuda_ok = bool(torch.cuda.is_available())
        cuda_runtime = torch.version.cuda
        if cuda_ok:
            try:
                cuda_name = torch.cuda.get_device_name(0)
                if not any(a["name"] == cuda_name for a in adapters):
                    adapters.append({"name": cuda_name, "vendor": _vendor(cuda_name), "evidence": "PyTorch CUDA"})
                gpu_name = "; ".join(dict.fromkeys([*gpu_names, cuda_name]))
                gpu_vendor = _vendor(cuda_name) if not gpu_names else ("Multiple" if len(set([*gpu_names, cuda_name])) > 1 else _vendor(cuda_name))
                vram = int(torch.cuda.get_device_properties(0).total_memory / 1024**2)
                evidence.append("PyTorch CUDA")
            except Exception as exc:
                notes.append(f"PyTorch CUDA query failed: {exc}")
        else:
            try:
                import torch_directml
                dml_device = torch_directml.device()
                torch.empty((1,), device=dml_device)
                directml_ok = True
                evidence.append("PyTorch DirectML device allocation")
            except Exception as exc:
                if gpu_vendor in ("AMD", "Intel"):
                    notes.append(f"DirectML not available for this adapter: {exc}")
            if gpu_vendor == "NVIDIA":
                notes.append("NVIDIA adapter detected, but this PyTorch build cannot access CUDA.")
    except Exception as exc:
        torch_version, cuda_ok, cuda_runtime = None, False, None
        notes.append(f"PyTorch unavailable: {exc}")

    if not gpu_name:
        notes.append("No display adapter details were exposed by the available operating-system tools.")
    backend = "CUDA" if cuda_ok else "DirectML" if directml_ok else "CPU"
    if backend == "CPU":
        notes.append("CPU backend selected; CPU workloads remain available.")
    return HardwareInfo(
        cpu_model=cpu, logical_cores=psutil.cpu_count(logical=True) or 1,
        physical_cores=psutil.cpu_count(logical=False),
        ram_total_gb=round(psutil.virtual_memory().total / 1024**3, 2),
        gpu_name=gpu_name, gpu_vendor=gpu_vendor, vram_total_mb=vram, driver_version=driver,
        cuda_available=cuda_ok, directml_available=directml_ok,
        cuda_runtime=str(cuda_runtime) if cuda_runtime else None, torch_version=torch_version,
        backend=backend, notes=notes, gpu_adapters=adapters,
        gpu_detection_source=", ".join(dict.fromkeys(evidence)) or None,
    )


def as_dict(info=None):
    return asdict(info or detect_hardware())
