# Copyright (c) 2026 Rayyan Anwar
import pytest

from ai_engine.accelerator import load_safetensors_mlp, run_safetensors_demo


def test_safe_model_loader_rejects_empty_payload():
    with pytest.raises(ValueError, match="non-empty"):
        load_safetensors_mlp(b"")


def test_safe_model_loader_rejects_oversized_payload():
    with pytest.raises(ValueError, match="128 MiB"):
        load_safetensors_mlp(b"x" * (128 * 1024 * 1024 + 1))


def test_safe_model_loader_requires_safetensors_dependency():
    pytest.importorskip("torch")
    pytest.importorskip("safetensors")
    with pytest.raises(ValueError, match="Invalid Safetensors"):
        load_safetensors_mlp(b"not a safetensors file")


def test_safe_model_load_and_inference():
    torch = pytest.importorskip("torch")
    save = pytest.importorskip("safetensors.torch").save
    state = {
        "fc1.weight": torch.randn(12, 8),
        "fc1.bias": torch.randn(12),
        "fc2.weight": torch.randn(3, 12),
        "fc2.bias": torch.randn(3),
    }
    model, metadata = load_safetensors_mlp(save(state))
    result = run_safetensors_demo(model, metadata["input_width"], batch=2)
    assert metadata["architecture"] == "CACE MLP v1"
    assert metadata["input_width"] == 8
    assert result["shape"] == [2, 3]


def test_safe_model_rejects_unexpected_tensor_keys():
    torch = pytest.importorskip("torch")
    save = pytest.importorskip("safetensors.torch").save
    with pytest.raises(ValueError, match="tensor keys"):
        load_safetensors_mlp(save({"arbitrary": torch.ones(2)}))


def test_safe_model_rejects_non_finite_weights():
    torch = pytest.importorskip("torch")
    save = pytest.importorskip("safetensors.torch").save
    state = {
        "fc1.weight": torch.full((2, 2), float("nan")),
        "fc1.bias": torch.zeros(2),
        "fc2.weight": torch.zeros(1, 2),
        "fc2.bias": torch.zeros(1),
    }
    with pytest.raises(ValueError, match="NaN or infinite"):
        load_safetensors_mlp(save(state))
