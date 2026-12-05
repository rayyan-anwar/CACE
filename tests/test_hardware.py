from core.hardware import _vendor, detect_hardware


def test_hardware_shape():
    h = detect_hardware()
    assert h.logical_cores >= 1
    assert h.ram_total_gb > 0
    assert h.backend in ("CPU", "CUDA")
    assert isinstance(h.cuda_available, bool)
    assert h.gpu_vendor is None or isinstance(h.gpu_vendor, str)


def test_gpu_vendor_identification():
    assert _vendor("AMD Radeon(TM) Vega 3 Graphics") == "AMD"
    assert _vendor("Intel UHD Graphics") == "Intel"
    assert _vendor("NVIDIA GeForce RTX") == "NVIDIA"
    assert _vendor("Apple M-series GPU") == "Apple"
    assert _vendor(None) is None
