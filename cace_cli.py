# Copyright (c) 2026 Rayyan Anwar
"""CACE terminal interface."""
from __future__ import annotations

import argparse
import json
import sys
import time
from dataclasses import asdict
from pathlib import Path

import psutil

from core.hardware import detect_hardware
from core.upgrade_advisor import analyze_bottlenecks, device_score, upgrade_recommendations
from core.workload_advisor import PROFILES, assess_workload
from monitoring.metrics import system_metrics


def snapshot():
    hardware = asdict(detect_hardware())
    metrics = system_metrics()
    try:
        usage = psutil.disk_usage(str(Path.home()))
        disk = {"percent": usage.percent, "free_gb": round(usage.free / 1024**3, 2)}
    except (OSError, PermissionError):
        disk = {"percent": 0, "free_gb": None}
    return hardware, metrics, disk


def emit(data, as_json=False):
    if as_json:
        print(json.dumps(data, indent=2, default=str))
    elif isinstance(data, dict):
        for key, value in data.items():
            print(f"{key.replace('_', ' ').title():26} {value}")
    elif isinstance(data, list):
        for item in data:
            print(f"[{item.get('severity', item.get('priority', 'INFO'))}] {item.get('component', item.get('upgrade', ''))}")
            print(f"  {item.get('evidence', item.get('reason', ''))}")
            print(f"  -> {item.get('action', item.get('advice', ''))}")


def main(argv=None):
    parser = argparse.ArgumentParser(prog="cace", description="CACE Terminal Intelligence | Understand your machine.")
    parser.add_argument("--json", action="store_true", help="Print machine-readable JSON output.")
    sub = parser.add_subparsers(dest="command")
    sub.add_parser("doctor", help="Run a system health and capability check.")
    sub.add_parser("scan", help="Show detected hardware and compute backend.")
    sub.add_parser("score", help="Show the transparent device readiness index.")
    sub.add_parser("bottleneck", help="Find current CPU, memory and storage pressure.")
    sub.add_parser("upgrade", help="Get compatibility-aware upgrade priorities.")
    workload = sub.add_parser("workload", help="Check whether this device is a sensible starting point for a workload.")
    workload.add_argument("name", nargs="?", help="Exact workload name; use 'list' to show available profiles.")
    bench = sub.add_parser("benchmark", help="Run a bounded CPU benchmark.")
    bench.add_argument("--size", type=int, default=100000, help="Vector elements (1 to 10,000,000).")
    bench.add_argument("--repeats", type=int, default=1, help="Number of repetitions.")
    report = sub.add_parser("report", help="Export a local PDF device health report.")
    report.add_argument("--pdf", action="store_true", help="Generate a PDF report.")
    watch = sub.add_parser("watch", help="Refresh live CPU and memory readings until Ctrl+C.")
    watch.add_argument("--interval", type=float, default=2.0, help="Refresh interval in seconds (minimum 1).")
    args = parser.parse_args(argv)

    if not args.command:
        parser.print_help()
        return 0
    if args.command == "workload" and args.name == "list":
        emit({"available_workloads": list(PROFILES)}, args.json)
        return 0
    if args.command == "watch":
        if args.interval < 1:
            parser.error("--interval must be at least 1 second")
        try:
            while True:
                metrics = system_metrics()
                if args.json:
                    print(json.dumps(metrics), flush=True)
                else:
                    print(f"CPU {metrics['cpu_percent']:5.1f}% | RAM {metrics['ram_percent']:5.1f}% ({metrics['ram_used_gb']:.1f}/{metrics['ram_total_gb']:.1f} GB)")
                time.sleep(args.interval)
        except KeyboardInterrupt:
            print("\nCACE watch stopped.")
        return 0

    hardware, metrics, disk = snapshot()
    score = device_score(hardware, metrics, disk)
    if args.command in ("scan", "doctor"):
        result = {"cpu": hardware["cpu_model"], "logical_threads": hardware["logical_cores"],
                  "ram_gb": hardware["ram_total_gb"], "graphics": hardware["gpu_name"] or "Not detected",
                  "compute_backend": hardware["backend"], "cuda": hardware["cuda_available"],
                  "directml": hardware["directml_available"], "live_cpu_percent": metrics["cpu_percent"],
                  "live_ram_percent": metrics["ram_percent"], "device_readiness_index": score["overall"]}
        if args.command == "doctor":
            result["status"] = "CPU mode ready" if hardware["backend"] == "CPU" else f"{hardware['backend']} backend detected"
            result["notes"] = hardware["notes"]
        emit(result, args.json)
    elif args.command == "score":
        emit(score, args.json)
    elif args.command == "bottleneck":
        emit(analyze_bottlenecks(hardware, metrics, disk), args.json)
    elif args.command == "upgrade":
        emit(upgrade_recommendations(hardware, metrics, disk), args.json)
    elif args.command == "workload":
        if not args.name:
            parser.error("workload needs a profile name; run 'cace workload list'")
        try:
            result = assess_workload(args.name, hardware["ram_total_gb"], hardware["logical_cores"],
                                     hardware["cuda_available"], hardware["directml_available"])
        except ValueError as exc:
            parser.error(str(exc))
        emit(result, args.json)
    elif args.command == "benchmark":
        from benchmark.runner import run_vector
        try:
            result = run_vector(size=args.size, repeats=args.repeats, try_cuda=False, try_directml=False)
        except (ValueError, MemoryError, TimeoutError, RuntimeError) as exc:
            print(f"CACE benchmark stopped safely: {exc}", file=sys.stderr)
            return 2
        emit(result, args.json)
    elif args.command == "report":
        if not args.pdf:
            parser.error("choose an export format: currently supported option is --pdf")
        try:
            from reports.health_pdf import build_health_pdf
            findings = analyze_bottlenecks(hardware, metrics, disk)
            upgrades = upgrade_recommendations(hardware, metrics, disk)
            output = Path.cwd() / "CACE-device-health-report.pdf"
            output.write_bytes(build_health_pdf(hardware, metrics, score, findings, upgrades))
        except ImportError:
            print("PDF support is optional. Install it with: python -m pip install '.[pdf]'", file=sys.stderr)
            return 2
        print(f"Saved local report: {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
