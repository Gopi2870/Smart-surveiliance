"""Thread-safe registry for active camera streams and metadata."""

import threading
from typing import Any, Dict, List, Optional


class CameraRegistry:
    """Tracks registered cameras and their active stream state."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._cameras: Dict[int, Dict[str, Any]] = {}

    def register(self, camera_id: int, source: str, name: str = "") -> None:
        with self._lock:
            self._cameras[camera_id] = {"id": camera_id, "source": source, "name": name, "active": True}

    def unregister(self, camera_id: int) -> bool:
        with self._lock:
            return self._cameras.pop(camera_id, None) is not None

    def get(self, camera_id: int) -> Optional[Dict[str, Any]]:
        with self._lock:
            return self._cameras.get(camera_id)

    def list_active(self) -> List[Dict[str, Any]]:
        with self._lock:
            return [cam for cam in self._cameras.values() if cam.get("active")]
