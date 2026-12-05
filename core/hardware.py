"""Best-effort cross-platform hardware discovery; never guesses hidden specs."""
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
    cuda_runtime: str | None
    torch_version: str | None
    backend: str
    notes: list[str]


def _command_output(command: list[str], timeout: int = 5) -> str:
    try:
        result = subprocess.run(
            command, capture_output=True, text=True, timeout=timeout, check=True
        )
        return result.stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return ""


def _system_gpus() -> list[str]:
    """List display adapters using native OS tools; optional tools may be absent."""
    system = platform.system()
    if system == "Windows":
        output = _command_output([
            "powershell", "-NoProfile", "-Command",
            "Get-CimInstance Win32_VideoController | ForEach-Object { $_.Name }",
        ])
        return [line.strip() for line in output.splitlines() if line.strip()]
    if system == "Linux":
        output = _command_output(["lspci"])
        return [
            line.split(": ", 1)[-1].strip()
            for line in output.splitlines()
            if re.search(r"\b(VGA compatible controller|3D controller|Display controller):", line, re.I)
        ]
    if system == "Darwin":
        output = _command_output(["system_profiler", "SPDisplaysDataType"])
        return re.findall(r"^\s*Chipset Model: (.+)$", output, re.M)
    return []


def _nvidia_smi():
    exe = shutil.which("nvidia-smi")
    if not exe:
        return None
    output = _command_output([
        exe, "--query-gpu=name,memory.total,driver_version",
        "--format=csv,noheader,nounits",
    ], timeout=4)
    if not output:
        return None
    try:
        name, mem, driver = [part.strip() for part in output.splitlines()[0].split(",")[:3]]
        return {"name": name, "vram": int(float(mem)), "driver": driver}
    except (IndexError, TypeError, ValueError):
        return None


def _vendor(name: str | None) -> str | None:
    if not name:
        return None
    value = name.lower()
    for needle, vendor in (
        ("nvidia", "NVIDIA"), ("geforce", "NVIDIA"), ("quadro", "NVIDIA"),
        ("amd", "AMD"), ("radeon", "AMD"), ("intel", "Intel"),
        ("apple", "Apple"),
    ):
        if needle in value:
            return vendor
    return "Other/Unknown"


def detect_hardware() -> HardwareInfo:
    notes = []
    cpu = platform.processor() or platform.machine() or "Unknown CPU"
    smi = _nvidia_smi()
    gpu_names = _system_gpus()
    if smi and smi["name"] not in gpu_names:
        gpu_names.insert(0, smi["name"])
    gpu_name = "; ".join(dict.fromkeys(gpu_names)) or None
    gpu_vendor = _vendor(gpu_name)

    try:
        import torch
        torch_version = str(torch.__version__)
        cuda_ok = bool(torch.cuda.is_available())
        cuda_runtime = torch.version.cuda
        if cuda_ok:
            try:
                gpu_name = torch.cuda.get_device_name(0)
                gpu_vendor = _vendor(gpu_name)
                vram = int(torch.cuda.get_device_properties(0).total_memory / 1024**2)
            except Exception as exc:
                notes.append(f"PyTorch CUDA query failed: {exc}")
                vram = (smi or {}).get("vram")
        else:
            vram = (smi or {}).get("vram")
            if gpu_vendor == "NVIDIA":
                notes.append("NVIDIA adapter detected, but this PyTorch build cannot access CUDA.")
    except Exception as exc:
        torch_version, cuda_ok, cuda_runtime = None, False, None
        vram = (smi or {}).get("vram")
        notes.append(f"PyTorch unavailable: {exc}")

    if not gpu_name:
        notes.append("No display adapter details were exposed by the available operating-system tools.")
    if not cuda_ok:
        notes.append("CPU backend selected; CPU workloads remain available.")
    return HardwareInfo(
        cpu_model=cpu,
        logical_cores=psutil.cpu_count(logical=True) or 1,
        physical_cores=psutil.cpu_count(logical=False),
        ram_total_gb=round(psutil.virtual_memory().total / 1024**3, 2),
        gpu_name=gpu_name,
        gpu_vendor=gpu_vendor,
        vram_total_mb=vram,
        driver_version=(smi or {}).get("driver"),
        cuda_available=cuda_ok,
        cuda_runtime=str(cuda_runtime) if cuda_runtime else None,
        torch_version=torch_version,
        backend="CUDA" if cuda_ok else "CPU",
        notes=notes,
    )


def as_dict(info=None):
    return asdict(info or detect_hardware())
