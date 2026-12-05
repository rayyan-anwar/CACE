from core.hardware import detect_hardware

def test_hardware_shape():
    h=detect_hardware()
    assert h.logical_cores >= 1
    assert h.ram_total_gb > 0
    assert h.backend in ("CPU","CUDA")
    assert isinstance(h.cuda_available,bool)
