"""Duplicate alert suppression using cooldown windows."""

import time
from typing import Dict, Tuple


class AlertDeduplicator:
    """Suppresses repeated alerts for the same (camera_id, label) within cooldown_sec."""

    def __init__(self, cooldown_sec: float = 30.0) -> None:
        self.cooldown_sec = cooldown_sec
        self._last_sent: Dict[Tuple[int, str], float] = {}

    def should_alert(self, camera_id: int, label: str) -> bool:
        now = time.monotonic()
        key = (camera_id, label.lower())
        last = self._last_sent.get(key)
        if last is not None and (now - last) < self.cooldown_sec:
            return False
        self._last_sent[key] = now
        return True
