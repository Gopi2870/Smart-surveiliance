"""Thread-safe model registry for caching loaded YOLO model instances."""

import threading
from typing import Any, Callable, Dict


class ModelRegistry:
    """Caches AI model instances by model path to avoid redundant disk loads."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._models: Dict[str, Any] = {}

    def get_or_load(self, model_path: str, loader_fn: Callable[[str], Any]) -> Any:
        with self._lock:
            if model_path not in self._models:
                self._models[model_path] = loader_fn(model_path)
            return self._models[model_path]

    def clear(self) -> None:
        with self._lock:
            self._models.clear()


model_registry = ModelRegistry()
