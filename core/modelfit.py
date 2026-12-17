# Copyright (c) 2026 Rayyan Anwar
"""Transparent local AI model memory estimates; no model is downloaded or loaded."""
from __future__ import annotations

import math
from numbers import Real


def estimate_model_fit(parameters_billions: float, quantization_bits: int = 4,
                       available_ram_gb: float | None = None,
                       available_vram_gb: float | None = None,
                       context_tokens: int | None = None,
                       kv_bytes_per_token: int | None = None) -> dict:
    if not isinstance(parameters_billions, Real) or isinstance(parameters_billions, bool) or not math.isfinite(float(parameters_billions)) or not 0.1 <= float(parameters_billions) <= 2000:
        raise ValueError("Parameter count must be a finite number between 0.1B and 2000B.")
    if quantization_bits not in (4, 8, 16, 32):
        raise ValueError("Quantization must be 4, 8, 16 or 32 bits.")
    for label, memory in (("RAM", available_ram_gb), ("VRAM", available_vram_gb)):
        if memory is not None and (
            not isinstance(memory, Real) or isinstance(memory, bool)
            or not math.isfinite(float(memory)) or memory < 0
        ):
            raise ValueError(f"Available {label} must be a finite non-negative number.")
    if context_tokens is not None and (not isinstance(context_tokens, int) or isinstance(context_tokens, bool) or context_tokens < 1):
        raise ValueError("Context tokens must be a positive integer.")
    if kv_bytes_per_token is not None and (not isinstance(kv_bytes_per_token, int) or isinstance(kv_bytes_per_token, bool) or kv_bytes_per_token < 0):
        raise ValueError("KV bytes per token must be a non-negative integer.")
    weights = float(parameters_billions) * quantization_bits / 8
    kv_gb = (context_tokens * kv_bytes_per_token / 1_000_000_000
             if context_tokens is not None and kv_bytes_per_token is not None else None)
    planned = weights * 1.25 + (kv_gb or 0)

    def fit(memory):
        if memory is None:
            return "unknown"
        return "likely_within_estimate" if memory >= planned else "insufficient_for_estimate"

    return {
        "parameters_billions": float(parameters_billions),
        "quantization_bits": quantization_bits,
        "weight_memory_gb": round(weights, 3),
        "planning_margin_percent": 25,
        "kv_cache_estimate_gb": round(kv_gb, 3) if kv_gb is not None else None,
        "planned_memory_gb": round(planned, 3),
        "ram_fit": fit(available_ram_gb),
        "vram_fit": fit(available_vram_gb),
        "notes": [
            "Weight estimate uses decimal GB and does not account for every quantization format's metadata.",
            "Planning estimate only; actual memory depends on architecture, runtime, context and offload strategy.",
            "A fit result does not confirm that a particular model or inference engine will run."
        ]
    }
