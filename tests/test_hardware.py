# Copyright (c) 2026 Rayyan Anwar
import sys
from types import SimpleNamespace

from core.hardware import _command_output, _nvidia_smi, _parse_nvidia_smi, _system_gpus, _vendor, detect_hardware


def test_hardware_shape():
    h = detect_hardware()
    assert h.logical_cores >= 1
    assert h.ram_total_gb > 0
    assert h.backend in ("CPU", "CUDA", "DirectML")
    assert isinstance(h.cuda_available, bool)
    assert isinstance(h.gpu_adapters, list)
    assert h.gpu_vendor is None or isinstance(h.gpu_vendor, str)


def test_gpu_vendor_identification():
    assert _vendor("AMD Radeon(TM) Vega 3 Graphics") == "AMD"
    assert _vendor("Intel UHD Graphics") == "Intel"
    assert _vendor("NVIDIA GeForce RTX") == "NVIDIA"
    assert _vendor("Apple M-series GPU") == "Apple"
    assert _vendor(None) is None


def test_missing_native_tool_is_nonfatal(monkeypatch):
    import subprocess
    monkeypatch.setattr(subprocess, "run", lambda *a, **k: (_ for _ in ()).throw(FileNotFoundError()))
    assert _command_output(["missing-native-tool"]) == ""


def test_missing_nvidia_smi_is_nonfatal(monkeypatch):
    import core.hardware as hardware
    monkeypatch.setattr(hardware.shutil, "which", lambda name: None)
    assert hardware._nvidia_smi() == []


def test_malformed_nvidia_smi_output_is_ignored():
    parsed = _parse_nvidia_smi("broken line\nNVIDIA RTX 4060, 8192, 555.1\nBad, not-a-number, driver")
    assert parsed == [{"name": "NVIDIA RTX 4060", "vram": 8192, "driver": "555.1"}]


def test_multiple_os_adapters_are_preserved(monkeypatch):
    import core.hardware as hardware
    monkeypatch.setattr(hardware.platform, "system", lambda: "Windows")
    monkeypatch.setattr(hardware, "_command_output", lambda *a, **k: "AMD Radeon Graphics\nIntel UHD Graphics")
    assert hardware._system_gpus() == ["AMD Radeon Graphics", "Intel UHD Graphics"]


def test_cuda_unavailable_keeps_cpu_fallback(monkeypatch):
    import core.hardware as hardware
    fake_torch = SimpleNamespace(
        __version__="test",
        version=SimpleNamespace(cuda=None),
        cuda=SimpleNamespace(is_available=lambda: False),
    )
    monkeypatch.setattr(hardware, "_system_gpus", lambda: [])
    monkeypatch.setattr(hardware, "_nvidia_smi", lambda: [])
    monkeypatch.setitem(sys.modules, "torch", fake_torch)
    result = hardware.detect_hardware()
    assert result.cuda_available is False
    assert result.backend == "CPU"


def test_amd_adapter_does_not_require_or_claim_cuda(monkeypatch):
    import core.hardware as hardware
    fake_torch = SimpleNamespace(
        __version__="cpu-test",
        version=SimpleNamespace(cuda=None),
        cuda=SimpleNamespace(is_available=lambda: False),
    )
    monkeypatch.setattr(hardware, "_system_gpus", lambda: ["AMD Radeon(TM) Vega 3 Graphics"])
    monkeypatch.setattr(hardware, "_nvidia_smi", lambda: [])
    monkeypatch.setitem(sys.modules, "torch", fake_torch)
    result = hardware.detect_hardware()
    assert result.gpu_vendor == "AMD"
    assert result.backend == "CPU"
    assert result.cuda_available is False
    assert result.directml_available is False
    assert result.gpu_adapters[0]["vendor"] == "AMD"



def test_directml_device_allocation_enables_backend(monkeypatch):
    import core.hardware as hardware

    fake_torch = SimpleNamespace(
        __version__="directml-test",
        version=SimpleNamespace(cuda=None),
        cuda=SimpleNamespace(is_available=lambda: False),
        empty=lambda *args, **kwargs: object(),
    )
    fake_directml = SimpleNamespace(device=lambda: "privateuseone:0")
    monkeypatch.setattr(hardware, "_system_gpus", lambda: ["AMD Radeon(TM) Vega 3 Graphics"])
    monkeypatch.setattr(hardware, "_nvidia_smi", lambda: [])
    monkeypatch.setitem(sys.modules, "torch", fake_torch)
    monkeypatch.setitem(sys.modules, "torch_directml", fake_directml)
    result = hardware.detect_hardware()
    assert result.gpu_vendor == "AMD"
    assert result.cuda_available is False
    assert result.directml_available is True
    assert result.backend == "DirectML"
    assert "PyTorch DirectML device allocation" in result.gpu_detection_source
