# Copyright (c) 2026 Rayyan Anwar
"""Best-effort local system telemetry with unavailable values kept explicit."""
import platform
import subprocess
import time
from pathlib import Path

import psutil


def system_metrics(storage_path=None):
    """Return a lightweight snapshot; no telemetry is uploaded or persisted."""
    vm = psutil.virtual_memory()
    metrics = {
        "cpu_percent": psutil.cpu_percent(interval=0.15),
        "ram_percent": vm.percent,
        "ram_used_gb": round(vm.used / 1024**3, 2),
        "ram_total_gb": round(vm.total / 1024**3, 2),
        "uptime_seconds": max(0, int(time.time() - psutil.boot_time())),
        "disk_percent": None,
        "disk_used_gb": None,
        "disk_total_gb": None,
        "disk_free_gb": None,
        "battery_percent": None,
        "battery_plugged": None,
        "battery_seconds_left": None,
        "battery_available": False,
    }

    try:
        disk = psutil.disk_usage(str(storage_path or Path.home()))
        metrics.update({
            "disk_percent": disk.percent,
            "disk_used_gb": round(disk.used / 1024**3, 2),
            "disk_total_gb": round(disk.total / 1024**3, 2),
            "disk_free_gb": round(disk.free / 1024**3, 2),
        })
    except (OSError, PermissionError):
        pass

    try:
        battery = psutil.sensors_battery()
        if battery is not None:
            metrics.update({
                "battery_percent": round(float(battery.percent), 1),
                "battery_plugged": battery.power_plugged,
                "battery_seconds_left": (
                    int(battery.secsleft)
                    if battery.secsleft not in (psutil.POWER_TIME_UNKNOWN, psutil.POWER_TIME_UNLIMITED)
                    else None
                ),
                "battery_available": True,
            })
    except (AttributeError, OSError, NotImplementedError):
        pass

    return metrics


def _windows_gpu_metrics():
    if platform.system() != "Windows":
        return None
    command = r"""$s = Get-Counter '\GPU Engine(*)\Utilization Percentage' -ErrorAction Stop
$v = @($s.CounterSamples | Where-Object { $_.InstanceName -match 'engtype_3D' } | ForEach-Object { [double]$_.CookedValue })
if ($v.Count -gt 0) { [math]::Round(($v | Measure-Object -Maximum).Maximum, 1) }"""
    try:
        result = subprocess.run(["powershell", "-NoProfile", "-Command", command],
                                capture_output=True, text=True, timeout=5, check=True)
        value = float(result.stdout.strip())
        return {"available": True, "gpu_percent": round(min(100.0, max(0.0, value)), 1),
                "memory_used_mb": None, "memory_total_mb": None, "temperature_c": None,
                "power_w": None, "source": "Windows GPU Engine counters",
                "metric_scope": "peak 3D engine"}
    except (OSError, ValueError, subprocess.SubprocessError):
        return None


def gpu_metrics(device_index=0):
    initialized = False
    try:
        import pynvml

        pynvml.nvmlInit()
        initialized = True
        count = pynvml.nvmlDeviceGetCount()
        if device_index < 0 or device_index >= count:
            raise ValueError(f"GPU index {device_index} is outside the {count} detected device(s).")
        handle = pynvml.nvmlDeviceGetHandleByIndex(device_index)
        util = pynvml.nvmlDeviceGetUtilizationRates(handle)
        mem = pynvml.nvmlDeviceGetMemoryInfo(handle)
        try:
            temp = pynvml.nvmlDeviceGetTemperature(handle, pynvml.NVML_TEMPERATURE_GPU)
        except Exception:
            temp = None
        try:
            power = pynvml.nvmlDeviceGetPowerUsage(handle) / 1000
        except Exception:
            power = None
        return {
            "available": True, "gpu_percent": util.gpu,
            "memory_used_mb": round(mem.used / 1024**2),
            "memory_total_mb": round(mem.total / 1024**2),
            "temperature_c": temp, "power_w": power,
            "source": "NVIDIA NVML", "metric_scope": "device",
        }
    except ValueError as exc:
        fallback = _windows_gpu_metrics() if device_index == 0 else None
        if fallback:
            return fallback
        return {"available": False, "reason": str(exc), "gpu_percent": None,
                "memory_used_mb": None, "memory_total_mb": None,
                "temperature_c": None, "power_w": None}
    except Exception as exc:
        fallback = _windows_gpu_metrics() if device_index == 0 else None
        if fallback:
            return fallback
        return {
            "available": False, "reason": str(exc), "gpu_percent": None,
            "memory_used_mb": None, "memory_total_mb": None,
            "temperature_c": None, "power_w": None,
        }
    finally:
        if initialized:
            try:
                pynvml.nvmlShutdown()
            except Exception:
                pass
