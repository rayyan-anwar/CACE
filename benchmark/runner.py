# Copyright (c) 2026 Rayyan Anwar
import statistics
import time

import numpy as np

from cpu_engine.compute import timed_matmul as cpu_matmul
from core.preflight import preflight


def run_matmul(size=512, repeats=3, try_cuda=True):
    if size < 16 or size > 4096:
        raise ValueError("Matrix size must be between 16 and 4096.")
    if repeats < 1:
        raise ValueError("Repeats must be at least 1.")
    cpu_check = preflight("matrix", size, "CPU")
    if not cpu_check["allowed"]:
        raise MemoryError(cpu_check["reason"])
    results = [cpu_matmul(size, repeats)]
    cuda_error = None
    if try_cuda:
        try:
            check = preflight("matrix", size, "CUDA")
            if not check["allowed"]:
                raise MemoryError(check["reason"])
            from cuda_engine.compute import timed_matmul as gpu_matmul
            results.append(gpu_matmul(size, repeats))
        except Exception as exc:
            cuda_error = str(exc)
    return {"results": results, "cuda_error": cuda_error, "preflight": cpu_check}


def run_vector(size=1_000_000, repeats=3, try_cuda=True):
    if size < 1 or size > 10_000_000:
        raise ValueError("Vector size must be between 1 and 10,000,000.")
    if repeats < 1:
        raise ValueError("Repeats must be at least 1.")
    cpu_check = preflight("vector", size, "CPU")
    if not cpu_check["allowed"]:
        raise MemoryError(cpu_check["reason"])
    rng = np.random.default_rng(7)
    a, b = rng.random(size, dtype=np.float32), rng.random(size, dtype=np.float32)
    samples = []
    for _ in range(repeats):
        start = time.perf_counter()
        c = a + b
        samples.append(time.perf_counter() - start)
    seconds = statistics.median(samples)
    results = [{
        "backend": "CPU/NumPy", "seconds": seconds,
        "best_seconds": min(samples), "worst_seconds": max(samples),
        "million_elements_per_second": size / seconds / 1e6,
        "size": size, "repeats": len(samples),
        "checksum": float(c[:min(100, size)].sum()),
    }]
    cuda_error = None
    if try_cuda:
        try:
            check = preflight("vector", size, "CUDA")
            if not check["allowed"]:
                raise MemoryError(check["reason"])
            from cuda_engine.compute import timed_vector_add
            results.append(timed_vector_add(size, repeats))
        except Exception as exc:
            cuda_error = str(exc)
    return {"results": results, "cuda_error": cuda_error, "preflight": cpu_check}
