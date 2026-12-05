# Copyright (c) 2026 Rayyan Anwar
import subprocess

import pytest

from benchmark.runner import run_matmul, run_vector, _run_cpu_worker


def test_benchmark_cpu_path():
    result = run_matmul(32, 1, try_cuda=False)
    assert len(result["results"]) == 1
    assert result["results"][0]["seconds"] > 0
    assert result["results"][0]["repeats"] == 1


def test_vector_benchmark_cpu_path():
    result = run_vector(1000, 1, try_cuda=False)
    assert len(result["results"]) == 1
    cpu = result["results"][0]
    assert cpu["seconds"] > 0
    assert cpu["size"] == 1000
    assert cpu["best_seconds"] <= cpu["worst_seconds"]
    assert cpu["backend"] == "CPU/NumPy"


def test_vector_benchmark_returns_cuda_status():
    result = run_vector(1000, 1)
    assert result["results"][0]["backend"] == "CPU/NumPy"
    assert "cuda_error" in result


def test_matrix_limit():
    with pytest.raises(ValueError):
        run_matmul(2)


@pytest.mark.parametrize("repeats", [0, -1])
def test_benchmarks_reject_nonpositive_repeats(repeats):
    with pytest.raises(ValueError, match="Repeats|repeats"):
        run_matmul(32, repeats, try_cuda=False)
    with pytest.raises(ValueError, match="Repeats|repeats"):
        run_vector(100, repeats)


@pytest.mark.parametrize("timeout", [0, -1])
def test_benchmarks_reject_nonpositive_timeout(timeout):
    with pytest.raises(ValueError, match="timeout_seconds"):
        run_matmul(32, 1, try_cuda=False, timeout_seconds=timeout)
    with pytest.raises(ValueError, match="timeout_seconds"):
        run_vector(100, 1, try_cuda=False, timeout_seconds=timeout)


def test_worker_timeout_kills_subprocess(monkeypatch):
    import benchmark.runner as runner
    def expire(*args, **kwargs):
        assert kwargs["timeout"] > 0
        raise subprocess.TimeoutExpired(args[0], kwargs["timeout"])
    monkeypatch.setattr(runner.subprocess, "run", expire)
    with pytest.raises(TimeoutError, match="terminated"):
        runner._run_cpu_worker("vector", 100, 1, runner.time.monotonic() + 1)


def test_worker_rejects_invalid_json(monkeypatch):
    import benchmark.runner as runner
    class Result:
        stdout = "not-json"
    monkeypatch.setattr(runner.subprocess, "run", lambda *a, **k: Result())
    with pytest.raises(RuntimeError, match="invalid output"):
        runner._run_cpu_worker("vector", 100, 1, runner.time.monotonic() + 5)
