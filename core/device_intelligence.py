# Copyright (c) 2026 Rayyan Anwar
"""Explainable health, model-memory, software and device comparison helpers."""
from dataclasses import dataclass

@dataclass(frozen=True)
class SoftwareProfile:
    name: str
    minimum_ram_gb: float
    recommended_ram_gb: float
    minimum_cores: int
    note: str

SOFTWARE_PROFILES = (
    SoftwareProfile("VS Code", 2, 4, 2, "Extensions and large workspaces increase memory use."),
    SoftwareProfile("Python data science", 8, 16, 4, "Large datasets and notebooks need additional RAM."),
    SoftwareProfile("Docker Desktop", 8, 16, 4, "Containers share host resources; multiple services need more memory."),
    SoftwareProfile("Android Studio", 8, 16, 4, "Emulators are resource-intensive; 16 GB or more is preferable."),
    SoftwareProfile("Blender (basic)", 8, 16, 4, "Complex scenes and rendering need substantially more resources."),
    SoftwareProfile("Video editing (1080p)", 16, 32, 6, "Codec, effects, footage and GPU acceleration affect performance."),
)

def health_status(cpu_percent: float, ram_percent: float) -> dict:
    if not 0 <= cpu_percent <= 100 or not 0 <= ram_percent <= 100:
        raise ValueError("CPU and RAM percentages must be between 0 and 100.")
    level = lambda value: "high" if value >= 90 else "elevated" if value >= 75 else "normal"
    recommendations = []
    if cpu_percent >= 75:
        recommendations.append("CPU load is high. Check active processes and allow the device to cool if needed.")
    if ram_percent >= 75:
        recommendations.append("RAM pressure is high. Close unused applications before running heavy workloads.")
    return {"cpu": level(cpu_percent), "ram": level(ram_percent), "recommendations": recommendations}

def estimate_model_memory(parameters_billions: float, quantization_bits: int = 4) -> dict:
    """Weight estimate plus 25% headroom; excludes KV cache and runtime-specific allocations."""
    if not 0.1 <= parameters_billions <= 2000:
        raise ValueError("Parameter count must be between 0.1B and 2000B.")
    if quantization_bits not in (4, 8, 16, 32):
        raise ValueError("Quantization must be 4, 8, 16 or 32 bits.")
    weights_gb = parameters_billions * quantization_bits / 8
    return {"parameters_billions": parameters_billions, "quantization_bits": quantization_bits,
            "weights_gb": round(weights_gb, 2), "estimated_total_gb": round(weights_gb * 1.25, 2),
            "headroom_percent": 25,
            "caveat": "Approximation only. Excludes KV cache, runtime allocations, fragmentation and OS memory. Actual requirements vary by model and inference engine."}

def assess_software(profile: SoftwareProfile, ram_gb: float, logical_cores: int) -> dict:
    if ram_gb <= 0 or logical_cores < 1:
        raise ValueError("RAM and logical CPU cores must be positive.")
    if ram_gb < profile.minimum_ram_gb or logical_cores < profile.minimum_cores:
        status = "Not recommended"
    elif ram_gb < profile.recommended_ram_gb:
        status = "Possible with constraints"
    else:
        status = "Good starting point"
    return {"software": profile.name, "status": status, "minimum_ram_gb": profile.minimum_ram_gb,
            "recommended_ram_gb": profile.recommended_ram_gb, "minimum_cores": profile.minimum_cores,
            "note": profile.note}

def compare_devices(primary: dict, other: dict) -> dict:
    for label, device in (("Primary", primary), ("Comparison", other)):
        if float(device.get("ram_gb", 0)) <= 0 or int(device.get("logical_cores", 0)) < 1:
            raise ValueError(f"{label} device needs positive RAM and logical core values.")
    return {"ram_difference_gb": round(float(primary["ram_gb"]) - float(other["ram_gb"]), 2),
            "logical_core_difference": int(primary["logical_cores"]) - int(other["logical_cores"]),
            "note": "This compares only entered RAM and logical-core counts, not real-world performance."}
