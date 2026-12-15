"""TTL-cached dashboard metrics aggregator."""

import time
from typing import Any, Callable, Dict, Optional


class MetricsCache:
    """Simple TTL cache for expensive dashboard metric computations."""

    def __init__(self, ttl_seconds: float = 15.0) -> None:
        self.ttl_seconds = ttl_seconds
        self._cached_at: float = 0.0
        self._value: Optional[Dict[str, Any]] = None

    def get_or_compute(self, compute_fn: Callable[[], Dict[str, Any]]) -> Dict[str, Any]:
        now = time.monotonic()
        if self._value is not None and (now - self._cached_at) < self.ttl_seconds:
            return self._value
        self._value = compute_fn()
        self._cached_at = now
        return self._value
