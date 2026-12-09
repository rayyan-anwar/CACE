"""Conservative local workload checks; estimates are safeguards, not guarantees."""
# Copyright (c) 2026 Rayyan Anwar
from __future__ import annotations

import psutil


def preflight(kind: str, size: int, backend: str = "CPU") -> dict:
    if kind not in {"matrix", "vector"}:
        raise ValueError("kind must be 'matrix' or 'vector'")
    if not isinstance(size, int) or size < 1:
        raise ValueError("size must be a positive integer")
    if backend not in {"CPU", "CUDA", "DirectML"}:
        raise ValueError("backend must be CPU, CUDA or DirectML")

    if kind == "matrix":
        if size > 4096:
            raise ValueError("Matrix size exceeds the 4096 limit.")
        estimated = 3 * size * size * 4
    else:
        if size > 10_000_000:
            raise ValueError("Vector size exceeds the 10,000,000 element limit.")
        estimated = 3 * size * 4

    available = psutil.virtual_memory().available
    if backend == "CUDA":
        try:
            import torch
            if not torch.cuda.is_available():
                return {"allowed": False, "reason": "CUDA is unavailable; select CPU.", "estimated_bytes": estimated}
            available, _ = torch.cuda.mem_get_info()
        except Exception as exc:
            return {"allowed": False, "reason": f"CUDA memory information unavailable: {exc}", "estimated_bytes": estimated}

    allowed = estimated <= available * 0.6
    return {
        "allowed": allowed, "backend": backend, "estimated_bytes": estimated,
        "available_bytes": available,
        "reason": None if allowed else "Estimated workload exceeds 60% of currently available memory; reduce the size.",
    }
