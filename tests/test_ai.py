# Copyright (c) 2026 Rayyan Anwar
def test_ai_device_info_is_safe():
    from ai_engine.accelerator import device_info
    info=device_info()
    assert "device" in info
