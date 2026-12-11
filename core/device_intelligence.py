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


def assess_bottlenecks(cpu_percent: float, ram_percent: float, disk_percent: float,
                       gpu_percent: float | None = None) -> dict:
    """Identify current resource pressure; this is a snapshot, not a benchmark."""
    values = (cpu_percent, ram_percent, disk_percent)
    if any(not 0 <= value <= 100 for value in values) or (gpu_percent is not None and not 0 <= gpu_percent <= 100):
        raise ValueError("Utilization values must be between 0 and 100.")
    readings = {"CPU": cpu_percent, "RAM": ram_percent, "Storage": disk_percent}
    if gpu_percent is not None:
        readings["GPU"] = gpu_percent
    ranked = sorted(readings.items(), key=lambda item: item[1], reverse=True)
    pressure = [{"component": name, "utilization_percent": round(value, 1),
                 "status": "high" if value >= 90 else "elevated" if value >= 75 else "normal"}
                for name, value in ranked]
    constrained = [item["component"] for item in pressure if item["status"] != "normal"]
    return {"primary_constraint": constrained[0] if constrained else "No current pressure detected",
            "readings": pressure,
            "recommendations": [f"{name} is under { 'high' if value >= 90 else 'elevated' } pressure; review active workloads and repeat the snapshot." for name, value in ranked if value >= 75],
            "caveat": "A single utilization snapshot cannot prove a persistent performance bottleneck. Compare during the workload that feels slow."}


def device_score(ram_gb: float, logical_cores: int, physical_cores: int | None = None,
                 vram_gb: float | None = None, cpu_percent: float | None = None,
                 ram_percent: float | None = None) -> dict:
    """Transparent capability/readiness indicators, not a benchmark ranking."""
    if ram_gb <= 0 or logical_cores < 1 or (physical_cores is not None and physical_cores < 1):
        raise ValueError("Device RAM and core counts must be positive.")
    cpu = min(100, round((physical_cores or logical_cores) / 16 * 100))
    memory = min(100, round(ram_gb / 32 * 100))
    graphics = min(100, round(vram_gb / 16 * 100)) if vram_gb and vram_gb > 0 else None
    readiness = round((cpu + memory + (graphics if graphics is not None else 0)) / (3 if graphics is not None else 2))
    pressure = None if cpu_percent is None or ram_percent is None else round((max(0, 100-cpu_percent) + max(0, 100-ram_percent))/2)
    return {"overall_readiness": readiness, "cpu_capability": cpu, "memory_capacity": memory,
            "graphics_memory": graphics, "current_headroom": pressure,
            "method": "CPU capability = physical/logical cores ÷ 16; memory = RAM ÷ 32 GB; graphics = dedicated VRAM ÷ 16 GB. Each is capped at 100. Overall is the mean of available capability indicators. Not a measured speed score."}


def upgrade_advice(ram_gb: float, logical_cores: int, physical_cores: int | None,
                   free_disk_gb: float, workload: str = "general", vram_gb: float | None = None) -> list[dict]:
    if ram_gb <= 0 or logical_cores < 1 or free_disk_gb < 0:
        raise ValueError("Hardware values must be positive (free disk may be zero).")
    advice = []
    if ram_gb < 16:
        advice.append({"priority": "High", "upgrade": "RAM", "suggestion": "Target 16 GB for development and multitasking; 32 GB for heavier data/creative workloads.", "reason": f"Detected system RAM: {ram_gb:g} GB."})
    if logical_cores <= 4:
        advice.append({"priority": "Medium", "upgrade": "CPU / platform", "suggestion": "Consider a newer 6-core or better platform only if sustained CPU-bound work is a regular bottleneck.", "reason": f"Detected logical CPU threads: {logical_cores}."})
    if free_disk_gb < 30:
        advice.append({"priority": "High", "upgrade": "Storage", "suggestion": "Free space first; if the drive is small or slow, consider a larger SSD.", "reason": f"Only {free_disk_gb:g} GB free."})
    if workload.lower() in ("ai", "3d", "video") and not vram_gb:
        advice.append({"priority": "Workload-dependent", "upgrade": "Graphics", "suggestion": "Check the exact application and codec/model requirements before buying a GPU. Integrated graphics may remain sufficient for light work.", "reason": "Dedicated VRAM was not reported; no GPU upgrade is assumed."})
    return advice or [{"priority": "Low", "upgrade": "No immediate upgrade", "suggestion": "Keep the current system and measure the slow workload before spending.", "reason": "The supplied specifications do not reveal an obvious capacity shortfall."}]
