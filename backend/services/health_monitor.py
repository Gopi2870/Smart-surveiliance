"""Operational health and readiness check aggregator."""

from typing import Callable, Dict


def evaluate_readiness(checks: Dict[str, Callable[[], bool]]) -> Dict[str, object]:
    """Run named readiness checks and return overall status."""
    results: Dict[str, bool] = {}
    for name, fn in checks.items():
        try:
            results[name] = bool(fn())
        except Exception:
            results[name] = False
    healthy = all(results.values())
    return {"status": "ready" if healthy else "degraded", "checks": results}
