"""Camera health and heartbeat monitoring."""

import time
from typing import Dict


class CameraHealthMonitor:
    """Tracks last-seen timestamps and online status for cameras."""

    def __init__(self, timeout_seconds: float = 15.0) -> None:
        self.timeout_seconds = timeout_seconds
        self._heartbeats: Dict[int, float] = {}

    def record_heartbeat(self, camera_id: int) -> None:
        self._heartbeats[camera_id] = time.monotonic()

    def is_online(self, camera_id: int) -> bool:
        last_seen = self._heartbeats.get(camera_id)
        if last_seen is None:
            return False
        return (time.monotonic() - last_seen) <= self.timeout_seconds
