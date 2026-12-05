import time
import numpy as np
from cpu_engine.compute import timed_matmul as cpu_matmul

def run_matmul(size=512, repeats=3, try_cuda=True):
    if size < 16 or size > 4096:
        raise ValueError("Matrix size must be between 16 and 4096.")
    results = [cpu_matmul(size, repeats)]
    cuda_error = None
    if try_cuda:
        try:
            from cuda_engine.compute import timed_matmul as gpu_matmul
            results.append(gpu_matmul(size, repeats))
        except Exception as exc:
            cuda_error = str(exc)
    return {"results": results, "cuda_error": cuda_error}

def run_vector(size=1_000_000, repeats=3):
    if size < 1 or size > 10_000_000:
        raise ValueError("Vector size must be between 1 and 10,000,000.")
    rng = np.random.default_rng(7)
    a, b = rng.random(size, dtype=np.float32), rng.random(size, dtype=np.float32)
    samples = []
    for _ in range(max(1, repeats)):
        t = time.perf_counter()
        c = a + b
        samples.append(time.perf_counter() - t)
    sec = min(samples)
    return {"backend": "CPU/NumPy", "seconds": sec,
            "million_elements_per_second": size / sec / 1e6,
            "size": size, "checksum": float(c[:min(100, size)].sum())}
