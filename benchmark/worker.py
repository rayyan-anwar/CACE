# Copyright (c) 2026 Rayyan Anwar
"""Isolated benchmark worker; parent process enforces a hard timeout."""
import json
import sys


def main():
    kind, size, repeats = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    backend = "directml" if kind.endswith("-directml") else "cuda" if kind.endswith("-cuda") else "cpu"
    operation = kind.removesuffix("-directml").removesuffix("-cuda")
    if backend == "directml":
        from directml_engine.compute import timed_matmul, timed_vector_add
        result = timed_matmul(size, repeats) if operation == "matrix" else timed_vector_add(size, repeats)
    elif backend == "cuda":
        from cuda_engine.compute import timed_matmul, timed_vector_add
        result = timed_matmul(size, repeats) if operation == "matrix" else timed_vector_add(size, repeats)
    elif operation == "matrix":
        from cpu_engine.compute import timed_matmul
        result = timed_matmul(size, repeats, timeout_seconds=3600)
    elif operation == "vector":
        import statistics
        import time
        import numpy as np
        rng = np.random.default_rng(7)
        a, b = rng.random(size, dtype=np.float32), rng.random(size, dtype=np.float32)
        samples = []
        for _ in range(repeats):
            start = time.perf_counter()
            c = a + b
            samples.append(time.perf_counter() - start)
        seconds = statistics.median(samples)
        result = {
            "backend": "CPU/NumPy", "seconds": seconds,
            "best_seconds": min(samples), "worst_seconds": max(samples),
            "million_elements_per_second": size / seconds / 1e6,
            "size": size, "repeats": len(samples),
            "checksum": float(c[:min(100, size)].sum()),
        }
    else:
        raise ValueError("Unknown benchmark kind")
    print(json.dumps(result))


if __name__ == "__main__":
    main()
