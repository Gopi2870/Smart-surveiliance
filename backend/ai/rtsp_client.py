"""RTSP connection retry and exponential backoff utilities."""

import time
from typing import Callable, TypeVar

T = TypeVar("T")


def connect_with_retry(
    connect_fn: Callable[[], T],
    max_attempts: int = 3,
    base_delay_sec: float = 0.5,
) -> T:
    """Attempt to establish a stream connection with exponential backoff."""
    last_exc: Exception | None = None
    for attempt in range(1, max(1, max_attempts) + 1):
        try:
            return connect_fn()
        except Exception as exc:
            last_exc = exc
            if attempt < max_attempts:
                time.sleep(base_delay_sec * (2 ** (attempt - 1)))
    raise RuntimeError(f"Failed to connect after {max_attempts} attempts: {last_exc}")
