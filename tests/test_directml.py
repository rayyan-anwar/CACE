# Copyright (c) 2026 Rayyan Anwar
import pytest

from core.preflight import preflight
from benchmark.runner import run_matmul, run_vector


def test_directml_preflight_uses_conservative_system_memory(monkeypatch):
    class Memory:
        available = 20_000_000
    monkeypatch.setattr("core.preflight.psutil.virtual_memory", lambda: Memory())
    result = preflight("matrix", 100, "DirectML")
    assert result["backend"] == "DirectML"
    assert result["estimated_bytes"] == 120_000
    assert result["allowed"] is True


def test_directml_preflight_rejects_memory_pressure(monkeypatch):
    class Memory:
        available = 100
    monkeypatch.setattr("core.preflight.psutil.virtual_memory", lambda: Memory())
    result = preflight("vector", 100, "DirectML")
    assert result["allowed"] is False


@pytest.mark.parametrize(("runner", "size"), [(run_matmul, 64), (run_vector, 1000)])
def test_directml_runner_uses_isolated_worker(monkeypatch, runner, size):
    import benchmark.runner as module
    calls = []
    monkeypatch.setattr(module, "preflight", lambda *args: {"allowed": True, "backend": args[2]})
    monkeypatch.setattr(module, "_run_cpu_worker", lambda *args: {"backend": "CPU"})
    def worker(kind, *args):
        calls.append(kind)
        return {"backend": "DirectML"}
    monkeypatch.setattr(module, "_run_worker", worker)
    if runner is run_matmul:
        result = runner(size=size, repeats=1, try_cuda=False, try_directml=True)
    else:
        result = runner(size=size, repeats=1, try_cuda=False, try_directml=True)
    assert calls == [("matrix" if runner is run_matmul else "vector") + "-directml"]
    assert [item["backend"] for item in result["results"]] == ["CPU", "DirectML"]
    assert result["directml_error"] is None


def test_directml_runner_reports_backend_failure_without_losing_cpu(monkeypatch):
    import benchmark.runner as module
    monkeypatch.setattr(module, "preflight", lambda *args: {"allowed": True, "backend": args[2]})
    monkeypatch.setattr(module, "_run_cpu_worker", lambda *args: {"backend": "CPU"})
    def worker(*args):
        raise RuntimeError("DirectML driver unavailable")
    monkeypatch.setattr(module, "_run_worker", worker)
    result = run_vector(size=1000, repeats=1, try_cuda=False, try_directml=True)
    assert [item["backend"] for item in result["results"]] == ["CPU"]
    assert "DirectML driver unavailable" in result["directml_error"]
