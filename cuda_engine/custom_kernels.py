"""Optional Numba CUDA kernels; imported only when explicitly requested."""
# Copyright (c) 2026 Rayyan Anwar
def numba_cuda_status():
    try:
        from numba import cuda
        return {"available": bool(cuda.is_available()), "reason": None}
    except Exception as exc:
        return {"available": False, "reason": str(exc)}

def vector_add_numba(a, b):
    import numpy as np
    from numba import cuda
    if not cuda.is_available():
        raise RuntimeError("Numba CUDA is unavailable.")
    a, b = np.asarray(a, dtype=np.float32), np.asarray(b, dtype=np.float32)
    if a.shape != b.shape:
        raise ValueError("Input arrays must have the same shape.")
    @cuda.jit
    def kernel(x, y, out):
        i = cuda.grid(1)
        if i < out.size:
            out[i] = x[i] + y[i]
    dx, dy = cuda.to_device(a), cuda.to_device(b)
    out = cuda.device_array_like(a)
    threads = 256
    kernel[(a.size + threads - 1)//threads, threads](dx, dy, out)
    return out.copy_to_host()
