# Copyright (c) 2026 Rayyan Anwar
"""Informational CACE plan catalogue; not a licence verifier."""
from dataclasses import dataclass
from typing import Tuple

@dataclass(frozen=True)
class Plan:
    key: str
    name: str
    price_inr: int | None
    billing: str
    audience: str
    features: Tuple[str, ...]

PLANS = (
    Plan("community", "CACE Community", 0, "Free forever", "Everyone", ("Basic hardware scan", "CPU-first benchmark", "Device health overview", "Basic workload readiness", "Basic bottleneck guidance", "Local dashboard and CLI basics")),
    Plan("personal", "CACE Personal", 499, "One-time proposed price", "Individual users", ("Everything in Community", "Advanced diagnostics and history", "PDF health reports", "Detailed upgrade guidance", "Advanced workload analysis")),
    Plan("professional", "CACE Professional", 999, "One-time proposed price", "Developers and professionals", ("Everything in Personal", "Developer toolkit and batch benchmarks", "Automation and structured exports", "Single-user commercial-use licence")),
    Plan("business", "CACE Business / Education", None, "Custom quotation", "Teams, colleges and labs", ("Multi-device licensing", "Centralized reports and administration", "Lab inventory and maintenance workflows", "Organization-wide deployment options")),
)

def get_plan(key: str) -> Plan:
    for plan in PLANS:
        if plan.key == key:
            return plan
    raise ValueError(f"Unknown CACE plan: {key}")

def current_entitlement() -> dict:
    return {"plan": "community", "status": "free", "paid_activation_available": False, "message": "CACE is currently in its free beta. Paid plans are proposals; purchases and licence activation are not yet available."}
