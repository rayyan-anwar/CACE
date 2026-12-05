# Copyright (c) 2026 Rayyan Anwar
import psutil


def system_metrics():
    vm = psutil.virtual_memory()
    return {
        "cpu_percent": psutil.cpu_percent(interval=0.15),
        "ram_percent": vm.percent,
        "ram_used_gb": round(vm.used / 1024**3, 2),
        "ram_total_gb": round(vm.total / 1024**3, 2),
    }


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
            "available": True,
            "gpu_percent": util.gpu,
            "memory_used_mb": round(mem.used / 1024**2),
            "memory_total_mb": round(mem.total / 1024**2),
            "temperature_c": temp,
            "power_w": power,
        }
    except Exception as exc:
        return {
            "available": False,
            "reason": str(exc),
            "gpu_percent": None,
            "memory_used_mb": None,
            "memory_total_mb": None,
            "temperature_c": None,
            "power_w": None,
        }
    finally:
        if initialized:
            try:
                pynvml.nvmlShutdown()
            except Exception:
                pass
