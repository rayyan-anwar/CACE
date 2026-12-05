"""PyTorch CUDA operations with explicit synchronization and graceful errors."""
# Copyright (c) 2026 Rayyan Anwar
import statistics
import time

import numpy as np


class CUDAUnavailable(RuntimeError):
    pass


def _torch_cuda():
    try:
        import torch
    except Exception as exc:
        raise CUDAUnavailable(f"PyTorch is unavailable: {exc}") from exc
    if not torch.cuda.is_available():
        raise CUDAUnavailable("CUDA is not available in the installed PyTorch runtime.")
    return torch


def matmul(a, b):
    torch = _torch_cuda()
    try:
        with torch.no_grad():
            ta = torch.as_tensor(a, dtype=torch.float32, device="cuda")
            tb = torch.as_tensor(b, dtype=torch.float32, device="cuda")
            out = ta @ tb
            torch.cuda.synchronize()
            return out.cpu().numpy()
    except torch.cuda.OutOfMemoryError as exc:
        torch.cuda.empty_cache()
        raise RuntimeError("CUDA out of memory; reduce the workload size.") from exc


def vector_add(a, b):
    torch = _torch_cuda()
    try:
        with torch.no_grad():
            out = torch.as_tensor(a, device="cuda") + torch.as_tensor(b, device="cuda")
            torch.cuda.synchronize()
            return out.cpu().numpy()
    except torch.cuda.OutOfMemoryError as exc:
        torch.cuda.empty_cache()
        raise RuntimeError("CUDA out of memory; reduce vector size.") from exc


def timed_vector_add(size: int, repeats: int = 3):
    torch = _torch_cuda()
    if size < 1 or repeats < 1:
        raise ValueError("size and repeats must be positive")
    try:
        a = torch.rand(size, device="cuda", dtype=torch.float32)
        b = torch.rand(size, device="cuda", dtype=torch.float32)
        _ = a + b
        torch.cuda.synchronize()
        samples = []
        for _ in range(repeats):
            start = time.perf_counter()
            out = a + b
            torch.cuda.synchronize()
            samples.append(time.perf_counter() - start)
        seconds = statistics.median(samples)
        checksum = float(out[:min(100, size)].sum().item())
        result = {
            "backend": "CUDA",
            "seconds": seconds,
            "best_seconds": min(samples),
            "worst_seconds": max(samples),
            "million_elements_per_second": size / seconds / 1e6,
            "size": size,
            "repeats": len(samples),
            "checksum": checksum,
        }
        del a, b, out
        torch.cuda.empty_cache()
        return result
    except torch.cuda.OutOfMemoryError as exc:
        torch.cuda.empty_cache()
        raise RuntimeError("CUDA out of memory; reduce vector size.") from exc


def timed_matmul(size: int, repeats: int = 3):
    torch = _torch_cuda()
    if size < 1:
        raise ValueError("size must be positive")
    if repeats < 1:
        raise ValueError("repeats must be positive")
    try:
        a = torch.rand((size, size), device="cuda", dtype=torch.float32)
        b = torch.rand((size, size), device="cuda", dtype=torch.float32)
        _ = a @ b
        torch.cuda.synchronize()
        samples = []
        for _ in range(repeats):
            start = time.perf_counter()
            c = a @ b
            torch.cuda.synchronize()
            samples.append(time.perf_counter() - start)
        seconds = statistics.median(samples)
        result = {
            "seconds": seconds,
            "best_seconds": min(samples),
            "worst_seconds": max(samples),
            "gflops": (2 * size**3 / seconds) / 1e9,
            "size": size,
            "backend": "CUDA",
            "repeats": len(samples),
        }
        del a, b, c
        torch.cuda.empty_cache()
        return result
    except torch.cuda.OutOfMemoryError as exc:
        torch.cuda.empty_cache()
        raise RuntimeError("CUDA out of memory; lower matrix size.") from exc
