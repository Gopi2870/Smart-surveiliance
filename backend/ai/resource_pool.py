"""Resource pool for limiting concurrent active camera streams."""

import threading
from typing import Set


class StreamResourcePool:
    """Enforces a maximum number of concurrent active camera streams."""

    def __init__(self, max_streams: int = 8) -> None:
        if max_streams <= 0:
            raise ValueError("max_streams must be positive")
        self.max_streams = max_streams
        self._lock = threading.Lock()
        self._active: Set[int] = set()

    def acquire(self, camera_id: int) -> bool:
        with self._lock:
            if camera_id in self._active:
                return True
            if len(self._active) >= self.max_streams:
                return False
            self._active.add(camera_id)
            return True

    def release(self, camera_id: int) -> None:
        with self._lock:
            self._active.discard(camera_id)

    def active_count(self) -> int:
        with self._lock:
            return len(self._active)
