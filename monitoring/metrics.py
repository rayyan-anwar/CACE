import psutil

def system_metrics():
    vm = psutil.virtual_memory()
    return {"cpu_percent": psutil.cpu_percent(interval=0.15),
            "ram_percent": vm.percent, "ram_used_gb": round(vm.used/1024**3, 2),
            "ram_total_gb": round(vm.total/1024**3, 2)}

def gpu_metrics():
    try:
        import pynvml
        pynvml.nvmlInit()
        h = pynvml.nvmlDeviceGetHandleByIndex(0)
        util = pynvml.nvmlDeviceGetUtilizationRates(h)
        mem = pynvml.nvmlDeviceGetMemoryInfo(h)
        try: temp = pynvml.nvmlDeviceGetTemperature(h, pynvml.NVML_TEMPERATURE_GPU)
        except Exception: temp = None
        try: power = pynvml.nvmlDeviceGetPowerUsage(h) / 1000
        except Exception: power = None
        return {"available": True, "gpu_percent": util.gpu,
                "memory_used_mb": round(mem.used/1024**2),
                "memory_total_mb": round(mem.total/1024**2),
                "temperature_c": temp, "power_w": power}
    except Exception as exc:
        return {"available": False, "reason": str(exc),
                "gpu_percent": None, "memory_used_mb": None,
                "memory_total_mb": None, "temperature_c": None, "power_w": None}
