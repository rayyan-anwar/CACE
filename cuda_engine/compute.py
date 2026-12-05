"""PyTorch CUDA operations with explicit synchronization and graceful errors."""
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

def timed_matmul(size: int, repeats: int = 3):
    torch = _torch_cuda()
    if size < 1:
        raise ValueError("size must be positive")
    try:
        a = torch.rand((size, size), device="cuda", dtype=torch.float32)
        b = torch.rand((size, size), device="cuda", dtype=torch.float32)
        _ = a @ b
        torch.cuda.synchronize()  # exclude lazy initialization / warm-up
        samples = []
        for _ in range(max(1, repeats)):
            start = __import__("time").perf_counter()
            c = a @ b
            torch.cuda.synchronize()
            samples.append(__import__("time").perf_counter() - start)
        seconds = min(samples)
        del a, b, c
        torch.cuda.empty_cache()
        return {"seconds": seconds, "gflops": (2 * size**3 / seconds) / 1e9,
                "size": size, "backend": "CUDA", "repeats": len(samples)}
    except torch.cuda.OutOfMemoryError as exc:
        torch.cuda.empty_cache()
        raise RuntimeError("CUDA out of memory; lower matrix size.") from exc
