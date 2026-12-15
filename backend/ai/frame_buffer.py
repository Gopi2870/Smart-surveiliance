"""Bounded latest-frame buffer for low-latency stream processing."""

import threading
from typing import Any, Optional


class LatestFrameBuffer:
    """Stores only the most recent frame to prevent queue lag."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._frame: Optional[Any] = None

    def put(self, frame: Any) -> None:
        with self._lock:
            self._frame = frame

    def get(self) -> Optional[Any]:
        with self._lock:
            return self._frame
