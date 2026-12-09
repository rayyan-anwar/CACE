"""Local PyTorch demos and safe, allow-listed Safetensors model loading."""
# Copyright (c) 2026 Rayyan Anwar

MAX_MODEL_BYTES = 128 * 1024 * 1024
MAX_MODEL_PARAMETERS = 25_000_000


def _select_device(torch):
    """Prefer CUDA, then optional DirectML, otherwise CPU."""
    if torch.cuda.is_available():
        return torch.device("cuda"), "CUDA"
    try:
        import torch_directml
        device = torch_directml.device()
        torch.empty((1,), device=device)
        return device, "DirectML"
    except Exception:
        return torch.device("cpu"), "CPU"


def device_info():
    try:
        import torch
        device, backend = _select_device(torch)
        return {"available": True, "device": str(device), "backend": backend,
                "torch_version": torch.__version__,
                "note": "DirectML is optional and requires a compatible Windows GPU and driver."}
    except Exception as exc:
        return {"available": False, "device": "CPU-only", "backend": "CPU", "error": str(exc)}


def tensor_demo(batch=1024, width=256):
    import torch
    if batch < 1 or batch > 65536 or width < 1 or width > 2048:
        raise ValueError("Batch/width outside safe demo limits.")
    device, backend = _select_device(torch)
    try:
        layer = torch.nn.Sequential(torch.nn.Linear(width, 128), torch.nn.ReLU(),
                                    torch.nn.Linear(128, 10)).to(device).eval()
        x = torch.randn(batch, width, device=device)
        with torch.no_grad():
            y = layer(x)
        if backend == "CUDA":
            torch.cuda.synchronize()
    except Exception as exc:
        if backend == "CPU":
            raise
        backend, device = "CPU", torch.device("cpu")
        layer = torch.nn.Sequential(torch.nn.Linear(width, 128), torch.nn.ReLU(),
                                    torch.nn.Linear(128, 10)).eval()
        with torch.no_grad():
            y = layer(torch.randn(batch, width, device=device))
        fallback_reason = str(exc)
    else:
        fallback_reason = None
    return {"device": str(device), "backend": backend, "fallback_reason": fallback_reason,
            "shape": list(y.shape), "sample_logits": y[0, :5].detach().cpu().tolist()}


def load_safetensors_mlp(payload: bytes):
    """Load only the fixed CACE MLP state-dict format; never unpickle model files."""
    if not isinstance(payload, bytes) or not payload:
        raise ValueError("Choose a non-empty .safetensors model file.")
    if len(payload) > MAX_MODEL_BYTES:
        raise ValueError("Model file exceeds the 128 MiB upload limit.")
    try:
        import torch
        from safetensors.torch import load
    except ImportError as exc:
        raise RuntimeError("Safe model loading needs the optional AI dependencies. Install requirements-ai.txt.") from exc
    try:
        state = load(payload)
    except Exception as exc:
        raise ValueError(f"Invalid Safetensors file: {exc}") from exc
    expected = {"fc1.weight", "fc1.bias", "fc2.weight", "fc2.bias"}
    if set(state) != expected:
        raise ValueError("Unsupported model. Expected the CACE MLP v1 tensor keys only.")
    w1, b1, w2, b2 = state["fc1.weight"], state["fc1.bias"], state["fc2.weight"], state["fc2.bias"]
    if any(not tensor.is_floating_point() for tensor in state.values()):
        raise ValueError("All model tensors must use a floating-point data type.")
    if w1.ndim != 2 or w2.ndim != 2 or b1.ndim != 1 or b2.ndim != 1:
        raise ValueError("Model tensor dimensions are invalid.")
    hidden, input_width = w1.shape
    output_width, hidden2 = w2.shape
    if not (1 <= input_width <= 2048 and 1 <= hidden <= 4096 and 1 <= output_width <= 1024
            and hidden == hidden2 and b1.shape[0] == hidden and b2.shape[0] == output_width):
        raise ValueError("Model dimensions are outside supported CACE MLP v1 limits.")
    parameters = sum(t.numel() for t in state.values())
    if parameters > MAX_MODEL_PARAMETERS:
        raise ValueError("Model exceeds the 25 million parameter safety limit.")
    if not all(torch.isfinite(t).all().item() for t in state.values()):
        raise ValueError("Model contains NaN or infinite parameter values.")
    import psutil
    estimated_bytes = parameters * 4 * 3
    if estimated_bytes > psutil.virtual_memory().available * 0.5:
        raise MemoryError("Model needs more than half of currently available system memory.")
    model = torch.nn.Sequential(torch.nn.Linear(input_width, hidden), torch.nn.ReLU(),
                                torch.nn.Linear(hidden, output_width))
    model.load_state_dict({"0.weight": w1, "0.bias": b1, "2.weight": w2, "2.bias": b2}, strict=True)
    device, backend = _select_device(torch)
    try:
        model = model.to(device)
    except Exception:
        device, backend = torch.device("cpu"), "CPU"
        model = model.to(device)
    model = model.eval()
    return model, {"architecture": "CACE MLP v1", "input_width": input_width,
        "hidden_width": hidden, "output_width": output_width, "parameters": parameters,
        "estimated_memory_mb": round(estimated_bytes / 1024**2, 2),
        "device": str(device), "backend": backend}


def run_safetensors_demo(model, input_width, batch=1):
    import psutil
    import torch
    if not 1 <= batch <= 4096 or not 1 <= input_width <= 2048:
        raise ValueError("Inference batch/input width outside safe limits.")
    parameters = sum(t.numel() for t in model.parameters())
    hidden_width, output_width = model[0].out_features, model[2].out_features
    estimated_bytes = (parameters + batch * (input_width + hidden_width + output_width)) * 4
    device = next(model.parameters()).device
    if device.type == "cuda":
        try:
            free, _ = torch.cuda.mem_get_info(device)
            if estimated_bytes > free * 0.5:
                model, device = model.to("cpu"), torch.device("cpu")
        except Exception:
            model, device = model.to("cpu"), torch.device("cpu")
    if estimated_bytes > psutil.virtual_memory().available * 0.5:
        raise MemoryError("Inference batch exceeds the conservative available-memory limit.")
    try:
        x = torch.randn(batch, input_width, device=device)
        with torch.inference_mode():
            output = model(x)
        if device.type == "cuda":
            torch.cuda.synchronize(device)
    except Exception as exc:
        if device.type == "cpu":
            raise
        model, device = model.to("cpu"), torch.device("cpu")
        with torch.inference_mode():
            output = model(torch.randn(batch, input_width, device=device))
        fallback_reason = str(exc)
    else:
        fallback_reason = None
    backend = "CUDA" if device.type == "cuda" else "DirectML" if device.type == "privateuseone" else "CPU"
    return {"device": str(device), "backend": backend, "fallback_reason": fallback_reason,
            "shape": list(output.shape),
            "sample_output": output[0, :min(8, output.shape[1])].detach().cpu().tolist()}
