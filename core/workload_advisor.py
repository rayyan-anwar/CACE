# Copyright (c) 2026 Rayyan Anwar
"""Conservative, explainable workload readiness estimates from detected hardware."""

from dataclasses import dataclass


@dataclass(frozen=True)
class WorkloadProfile:
    name: str
    min_ram_gb: float
    recommended_ram_gb: float
    min_logical_cores: int
    description: str
    caveat: str


PROFILES = {
    "Everyday productivity": WorkloadProfile(
        "Everyday productivity", 4, 8, 2,
        "Office apps, browsing, video calls and light multitasking.",
        "Many open browser tabs can increase memory use substantially.",
    ),
    "Web and Python development": WorkloadProfile(
        "Web and Python development", 4, 8, 4,
        "Code editors, local development servers, Python scripts and small projects.",
        "Large IDEs, containers and multiple services need more memory.",
    ),
    "Data analysis": WorkloadProfile(
        "Data analysis", 8, 16, 4,
        "Pandas, notebooks and small-to-medium tabular datasets.",
        "Dataset size and concurrent tools can dominate memory requirements.",
    ),
    "Photo and light creative work": WorkloadProfile(
        "Photo and light creative work", 8, 16, 4,
        "Basic photo editing and light design tasks.",
        "Large RAW files, layers and GPU effects need more RAM and graphics support.",
    ),
    "Video editing": WorkloadProfile(
        "Video editing", 16, 32, 6,
        "Basic 1080p editing with modest projects.",
        "Codec, resolution, effects and GPU acceleration strongly affect performance.",
    ),
    "Local small AI models": WorkloadProfile(
        "Local small AI models", 8, 16, 4,
        "Experimenting with compact, quantized models where the runtime supports the CPU.",
        "Actual model fit depends on model size, quantization, context length and runtime. GPU acceleration is not assumed.",
    ),
    "Local 7B-class AI models": WorkloadProfile(
        "Local 7B-class AI models", 16, 32, 6,
        "Trying a quantized 7B-class model locally.",
        "Model weights, runtime overhead and context memory vary; 16 GB is a cautious floor, not a guarantee.",
    ),
}

def assess_workload(profile_name: str, ram_gb: float, logical_cores: int,
                    cuda_available: bool = False) -> dict:
    """Return a conservative estimate; never claims a benchmark or compatibility test."""
    if profile_name not in PROFILES:
        raise ValueError(f"Unknown workload profile: {profile_name}")
    if ram_gb <= 0 or logical_cores < 1:
        raise ValueError("Hardware values must be positive")

    profile = PROFILES[profile_name]
    if ram_gb < profile.min_ram_gb or logical_cores < profile.min_logical_cores:
        status = "Not recommended"
        level = "poor"
    elif ram_gb < profile.recommended_ram_gb:
        status = "Possible with constraints"
        level = "caution"
    else:
        status = "Good starting point"
        level = "good"

    notes = [profile.description, profile.caveat,
             "This is a rule-based estimate from reported RAM and logical CPU cores, not a live compatibility test or performance guarantee."]
    if "AI" in profile_name and not cuda_available:
        notes.append("No CUDA backend detected. CPU-only execution may be slow; AMD/Intel/Apple GPU acceleration is not inferred.")
    if logical_cores < 4:
        notes.append("Low logical-core count may limit multitasking and parallel workloads.")
    return {
        "workload": profile.name,
        "status": status,
        "level": level,
        "detected_ram_gb": round(float(ram_gb), 2),
        "minimum_ram_gb": profile.min_ram_gb,
        "recommended_ram_gb": profile.recommended_ram_gb,
        "logical_cores": int(logical_cores),
        "minimum_logical_cores": profile.min_logical_cores,
        "cuda_detected": bool(cuda_available),
        "notes": notes,
    }
