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


def timed_matmul(size: int, repeats: int = 3, timeout_seconds: float = 120):
    if size < 1:
        raise ValueError("size must be positive")
    if repeats < 1:
        raise ValueError("repeats must be positive")
    if timeout_seconds <= 0:
        raise ValueError("timeout_seconds must be positive")
    deadline = time.monotonic() + timeout_seconds

    def check_timeout():
        if time.monotonic() >= deadline:
            raise TimeoutError(f"CPU matrix benchmark exceeded {timeout_seconds:g} seconds.")

    rng = np.random.default_rng(42)
    a = rng.random((size, size), dtype=np.float32)
    b = rng.random((size, size), dtype=np.float32)
    check_timeout()
    matmul(a, b)  # warm-up
    check_timeout()
    samples = []
    for _ in range(repeats):
        start = time.perf_counter()
        matmul(a, b)
        samples.append(time.perf_counter() - start)
        check_timeout()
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
