# Copyright (c) 2026 Rayyan Anwar
import pytest

from ai_engine.accelerator import load_safetensors_mlp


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
