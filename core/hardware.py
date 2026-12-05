"""Best-effort hardware discovery. Missing optional tools are reported, never guessed."""
from __future__ import annotations
import platform, subprocess, shutil
from dataclasses import dataclass, asdict
import psutil

@dataclass
class HardwareInfo:
    cpu_model: str
    logical_cores: int
    physical_cores: int | None
    ram_total_gb: float
    gpu_name: str | None
    vram_total_mb: int | None
    driver_version: str | None
    cuda_available: bool
    cuda_runtime: str | None
    torch_version: str | None
    backend: str
    notes: list[str]

def _nvidia_smi():
    exe = shutil.which("nvidia-smi")
    if not exe:
        return None
    try:
        p = subprocess.run(
            [exe, "--query-gpu=name,memory.total,driver_version",
             "--format=csv,noheader,nounits"],
            capture_output=True, text=True, timeout=4, check=True
        )
        line = p.stdout.strip().splitlines()[0]
        name, mem, driver = [x.strip() for x in line.split(",")[:3]]
        return {"name": name, "vram": int(float(mem)), "driver": driver}
    except Exception:
        return None

def detect_hardware() -> HardwareInfo:
    notes = []
    cpu = platform.processor() or platform.machine() or "Unknown CPU"
    smi = _nvidia_smi()
    try:
        import torch
        torch_version = torch.__version__
        cuda_ok = bool(torch.cuda.is_available())
        cuda_runtime = torch.version.cuda
        if cuda_ok:
            try:
                gpu_name = torch.cuda.get_device_name(0)
                props = torch.cuda.get_device_properties(0)
                vram = int(props.total_memory / (1024 * 1024))
            except Exception as exc:
                notes.append(f"PyTorch CUDA query failed: {exc}")
                gpu_name, vram = (smi or {}).get("name"), (smi or {}).get("vram")
        else:
            gpu_name = (smi or {}).get("name")
            vram = (smi or {}).get("vram")
            if smi:
                notes.append("NVIDIA GPU/driver detected, but this PyTorch build cannot access CUDA.")
    except Exception as exc:
        torch_version, cuda_ok, cuda_runtime = None, False, None
        gpu_name, vram = (smi or {}).get("name"), (smi or {}).get("vram")
        notes.append(f"PyTorch unavailable: {exc}")
    if not smi and not gpu_name:
        notes.append("No NVIDIA GPU was detected through available tools.")
    if not cuda_ok:
        notes.append("CPU backend selected.")
    return HardwareInfo(
        cpu_model=cpu, logical_cores=psutil.cpu_count(logical=True) or 1,
        physical_cores=psutil.cpu_count(logical=False),
        ram_total_gb=round(psutil.virtual_memory().total / 1024**3, 2),
        gpu_name=gpu_name, vram_total_mb=vram,
        driver_version=(smi or {}).get("driver"),
        cuda_available=cuda_ok, cuda_runtime=str(cuda_runtime) if cuda_runtime else None,
        torch_version=str(torch_version) if torch_version else None,
        backend="CUDA" if cuda_ok else "CPU", notes=notes
    )

def as_dict(info=None):
    return asdict(info or detect_hardware())
