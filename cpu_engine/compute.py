# Copyright (c) 2026 Rayyan Anwar
import statistics
import time

import numpy as np


def matmul(a, b):
    return np.matmul(a, b)


def vector_add(a, b):
    return np.add(a, b)


def reduction(a):
    return np.sum(a)


def elementwise(a, scalar=2.0):
    return np.sin(a) * scalar


def timed_matmul(size: int, repeats: int = 3):
    if size < 1:
        raise ValueError("size must be positive")
    if repeats < 1:
        raise ValueError("repeats must be positive")
    rng = np.random.default_rng(42)
    a = rng.random((size, size), dtype=np.float32)
    b = rng.random((size, size), dtype=np.float32)
    matmul(a, b)  # warm-up
    samples = []
    for _ in range(repeats):
        start = time.perf_counter()
        matmul(a, b)
        samples.append(time.perf_counter() - start)
    seconds = statistics.median(samples)
    return {
        "seconds": seconds,
        "best_seconds": min(samples),
        "worst_seconds": max(samples),
        "gflops": (2 * size**3 / seconds) / 1e9,
        "size": size,
        "backend": "CPU",
        "repeats": len(samples),
    }
