"""DirectML matrix/vector benchmarks, isolated by benchmark.worker."""
# Copyright (c) 2026 Rayyan Anwar
import statistics
import time


def _runtime():
    try:
        import torch
        import torch_directml
        device = torch_directml.device()
        torch.empty((1,), device=device)
        return torch, device
    except Exception as exc:
        raise RuntimeError(f"DirectML is unavailable: {exc}") from exc


def timed_matmul(size: int, repeats: int = 3):
    if size < 16 or size > 4096 or repeats < 1:
        raise ValueError("Invalid DirectML matrix size or repetition count.")
    torch, device = _runtime()
    try:
        a = torch.rand((size, size), device=device, dtype=torch.float32)
        b = torch.rand((size, size), device=device, dtype=torch.float32)
        _ = a @ b
        samples = []
        for _ in range(repeats):
            start = time.perf_counter()
            c = a @ b
            _ = c[0, 0].item()
            samples.append(time.perf_counter() - start)
        seconds = statistics.median(samples)
        return {"backend": "DirectML", "seconds": seconds, "best_seconds": min(samples),
                "worst_seconds": max(samples), "gflops": 2 * size**3 / seconds / 1e9,
                "size": size, "repeats": len(samples)}
    except Exception as exc:
        raise RuntimeError(f"DirectML matrix operation failed: {exc}") from exc


def timed_vector_add(size: int, repeats: int = 3):
    if size < 1 or size > 10_000_000 or repeats < 1:
        raise ValueError("Invalid DirectML vector size or repetition count.")
    torch, device = _runtime()
    try:
        a = torch.rand(size, device=device, dtype=torch.float32)
        b = torch.rand(size, device=device, dtype=torch.float32)
        _ = a + b
        samples = []
        for _ in range(repeats):
            start = time.perf_counter()
            c = a + b
            checksum = float(c[:min(100, size)].sum().item())
            samples.append(time.perf_counter() - start)
        seconds = statistics.median(samples)
        return {"backend": "DirectML", "seconds": seconds, "best_seconds": min(samples),
                "worst_seconds": max(samples), "million_elements_per_second": size / seconds / 1e6,
                "size": size, "repeats": len(samples), "checksum": checksum}
    except Exception as exc:
        raise RuntimeError(f"DirectML vector operation failed: {exc}") from exc
