"""Small local PyTorch inference demo; no model download or paid API."""
# Copyright (c) 2026 Rayyan Anwar
def device_info():
    try:
        import torch
        device = "cuda" if torch.cuda.is_available() else "cpu"
        return {"available": True, "device": device, "torch_version": torch.__version__}
    except Exception as exc:
        return {"available": False, "device": "CPU-only", "error": str(exc)}

def tensor_demo(batch=1024, width=256):
    import torch
    if batch < 1 or batch > 65536 or width < 1 or width > 2048:
        raise ValueError("Batch/width outside safe demo limits.")
    device = "cuda" if torch.cuda.is_available() else "cpu"
    x = torch.randn(batch, width, device=device)
    layer = torch.nn.Sequential(
        torch.nn.Linear(width, 128), torch.nn.ReLU(),
        torch.nn.Linear(128, 10)
    ).to(device).eval()
    with torch.no_grad():
        y = layer(x)
    if device == "cuda":
        torch.cuda.synchronize()
    return {"device": device, "shape": list(y.shape),
            "sample_logits": y[0, :5].detach().cpu().tolist()}
