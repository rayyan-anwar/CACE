# Copyright (c) 2026 Rayyan Anwar
"""Explainable, conservative device scoring and upgrade guidance."""
from __future__ import annotations

def device_score(hardware: dict, metrics: dict, disk: dict | None = None) -> dict:
    cores = max(1, int(hardware.get("logical_cores") or 1))
    ram = max(0.5, float(hardware.get("ram_total_gb") or 0.5))
    cpu = max(0.0, min(100.0, float(metrics.get("cpu_percent") or 0)))
    memory = max(0.0, min(100.0, float(metrics.get("ram_percent") or 0)))
    # Capacity indicators, not benchmark/performance claims.
    cpu_capacity = min(100, round(25 + cores * 6.25))
    memory_capacity = min(100, round(ram * 6.25))
    gpu_detected = bool(hardware.get("gpu_name"))
    gpu_compute = 100 if hardware.get("cuda_available") or hardware.get("directml_available") else 25 if gpu_detected else 0
    overall = round(cpu_capacity * .35 + memory_capacity * .35 + gpu_compute * .15 + (100 - memory) * .075 + (100 - cpu) * .075)
    disk_percent = float((disk or {}).get("percent", 0))
    return {"overall": max(0, min(100, overall)), "cpu_capacity": cpu_capacity,
            "memory_capacity": memory_capacity, "gpu_compute_readiness": gpu_compute,
            "live_cpu_headroom": round(100-cpu), "live_memory_headroom": round(100-memory),
            "disk_pressure": round(disk_percent), "method": "Capacity/readiness index; not a benchmark, rating of quality, or guarantee."}

def analyze_bottlenecks(hardware: dict, metrics: dict, disk: dict | None = None) -> list[dict]:
    findings=[]
    cpu=float(metrics.get("cpu_percent") or 0); ram=float(metrics.get("ram_percent") or 0)
    if cpu >= 85: findings.append({"component":"CPU","severity":"High","evidence":f"Current utilization {cpu:.0f}%","action":"Close or pause competing CPU-heavy tasks; repeat the reading after a few minutes."})
    elif cpu >= 70: findings.append({"component":"CPU","severity":"Moderate","evidence":f"Current utilization {cpu:.0f}%","action":"Check background processes before starting another heavy workload."})
    if ram >= 85: findings.append({"component":"RAM","severity":"High","evidence":f"Current memory use {ram:.0f}%","action":"Close unused applications; consider more RAM if this is typical during your workload."})
    elif ram >= 70: findings.append({"component":"RAM","severity":"Moderate","evidence":f"Current memory use {ram:.0f}%","action":"Keep memory headroom for large projects and multitasking."})
    disk_percent=float((disk or {}).get("percent",0))
    if disk_percent >= 90: findings.append({"component":"Storage","severity":"High","evidence":f"Disk usage {disk_percent:.0f}%","action":"Free storage space; an SSD upgrade only helps if storage speed or capacity is the actual constraint."})
    elif disk_percent >= 80: findings.append({"component":"Storage","severity":"Moderate","evidence":f"Disk usage {disk_percent:.0f}%","action":"Review large files and maintain free working space."})
    if not hardware.get("cuda_available") and not hardware.get("directml_available"):
        findings.append({"component":"AI acceleration","severity":"Information","evidence":"No supported CUDA/DirectML compute backend confirmed","action":"CPU workloads remain available. Check runtime and driver support before buying a GPU."})
    if not findings: findings.append({"component":"No active pressure detected","severity":"Low","evidence":"Current CPU, RAM and storage readings are below advisory thresholds","action":"Recheck while running your real workload; a single snapshot cannot identify every bottleneck."})
    return findings

def upgrade_recommendations(hardware: dict, metrics: dict, disk: dict | None = None) -> list[dict]:
    recs=[]
    ram=float(hardware.get("ram_total_gb") or 0); usage=float(metrics.get("ram_percent") or 0)
    cores=int(hardware.get("logical_cores") or 1); disk_use=float((disk or {}).get("percent",0))
    if ram < 8 or (ram < 16 and usage >= 80):
        recs.append({"priority":"High" if usage>=85 or ram<8 else "Medium","upgrade":"RAM capacity","reason":f"{ram:g} GB installed; current use {usage:.0f}%.","advice":"Check motherboard/laptop maximum, available slots, memory type and channel support before purchase."})
    if cores <= 4:
        recs.append({"priority":"Medium","upgrade":"CPU platform","reason":f"{cores} logical CPU threads detected.","advice":"Consider a newer CPU/platform only if sustained CPU-bound work is limiting you; verify socket, cooling and board compatibility."})
    if disk_use >= 85:
        recs.append({"priority":"Medium","upgrade":"Storage capacity","reason":f"System volume is {disk_use:.0f}% used.","advice":"First remove unwanted files. If capacity remains insufficient, verify drive interface and physical compatibility."})
    if not hardware.get("cuda_available") and not hardware.get("directml_available"):
        recs.append({"priority":"Conditional","upgrade":"GPU compute","reason":"No supported CUDA or DirectML backend was confirmed.","advice":"Do not buy based on adapter name alone. Match software/runtime support, VRAM needs, power supply and physical clearance to the workload."})
    if not recs: recs.append({"priority":"Low","upgrade":"No immediate upgrade indicated","reason":"Current hardware indicators do not show a clear capacity shortfall.","advice":"Measure during your actual workload before spending on upgrades."})
    return recs
