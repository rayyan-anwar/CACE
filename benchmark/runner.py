# Copyright (c) 2026 Rayyan Anwar
import json
import subprocess
import sys
import time
from pathlib import Path

from core.preflight import preflight


def _deadline(timeout_seconds):
    if timeout_seconds <= 0:
        raise ValueError("timeout_seconds must be positive")
    return time.monotonic() + timeout_seconds


def _run_cpu_worker(kind, size, repeats, deadline):
    remaining = deadline - time.monotonic()
    if remaining <= 0:
        raise TimeoutError("Benchmark time limit exceeded before the workload started.")
    root = Path(__file__).resolve().parents[1]
    try:
        completed = subprocess.run(
            [sys.executable, "-m", "benchmark.worker", kind, str(size), str(repeats)],
            cwd=root, capture_output=True, text=True, timeout=remaining, check=True,
        )
    except subprocess.TimeoutExpired as exc:
        raise TimeoutError(
            "CPU benchmark exceeded its time limit and the worker process was terminated."
        ) from exc
    except subprocess.CalledProcessError as exc:
        raise RuntimeError(exc.stderr.strip() or "CPU benchmark worker failed.") from exc
    try:
        return json.loads(completed.stdout)
    except json.JSONDecodeError as exc:
        raise RuntimeError("CPU benchmark worker returned invalid output.") from exc


def run_matmul(size=512, repeats=3, try_cuda=True, timeout_seconds=120):
    if size < 16 or size > 4096:
        raise ValueError("Matrix size must be between 16 and 4096.")
    if repeats < 1:
        raise ValueError("Repeats must be at least 1.")
    deadline = _deadline(timeout_seconds)
    cpu_check = preflight("matrix", size, "CPU")
    if not cpu_check["allowed"]:
        raise MemoryError(cpu_check["reason"])
    results = [_run_cpu_worker("matrix", size, repeats, deadline)]
    cuda_error = None
    if try_cuda:
        try:
            if time.monotonic() >= deadline:
                raise TimeoutError("Benchmark time limit reached before CUDA execution.")
            check = preflight("matrix", size, "CUDA")
            if not check["allowed"]:
                raise MemoryError(check["reason"])
            from cuda_engine.compute import timed_matmul as gpu_matmul
            results.append(gpu_matmul(size, repeats))
        except Exception as exc:
            cuda_error = str(exc)
    return {"results": results, "cuda_error": cuda_error, "preflight": cpu_check}


def run_vector(size=1_000_000, repeats=3, try_cuda=True, timeout_seconds=120):
    if size < 1 or size > 10_000_000:
        raise ValueError("Vector size must be between 1 and 10,000,000.")
    if repeats < 1:
        raise ValueError("Repeats must be at least 1.")
    deadline = _deadline(timeout_seconds)
    cpu_check = preflight("vector", size, "CPU")
    if not cpu_check["allowed"]:
        raise MemoryError(cpu_check["reason"])
    results = [_run_cpu_worker("vector", size, repeats, deadline)]
    cuda_error = None
    if try_cuda:
        try:
            if time.monotonic() >= deadline:
                raise TimeoutError("Benchmark time limit reached before CUDA execution.")
            check = preflight("vector", size, "CUDA")
            if not check["allowed"]:
                raise MemoryError(check["reason"])
            from cuda_engine.compute import timed_vector_add
            results.append(timed_vector_add(size, repeats))
        except Exception as exc:
            cuda_error = str(exc)
    return {"results": results, "cuda_error": cuda_error, "preflight": cpu_check}
