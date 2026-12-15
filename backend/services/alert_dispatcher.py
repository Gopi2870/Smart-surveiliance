"""Reliable alert dispatch with retry support."""

from typing import Any, Callable, Dict


def dispatch_with_retry(
    send_fn: Callable[[Dict[str, Any]], bool],
    payload: Dict[str, Any],
    max_attempts: int = 3,
) -> bool:
    """Attempt to dispatch an alert payload up to max_attempts times."""
    for _ in range(max(1, max_attempts)):
        try:
            if send_fn(payload):
                return True
        except Exception:
            continue
    return False
