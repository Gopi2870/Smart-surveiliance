"""Lightweight background task runner with status tracking."""

import uuid
from concurrent.futures import ThreadPoolExecutor
from typing import Any, Callable, Dict


class BackgroundTaskRunner:
    """Executes background jobs in a thread pool and tracks their status."""

    def __init__(self, max_workers: int = 4):
        self._executor = ThreadPoolExecutor(max_workers=max_workers)
        self._statuses: Dict[str, str] = {}

    def submit(self, fn: Callable[..., Any], *args: Any, **kwargs: Any) -> str:
        task_id = str(uuid.uuid4())
        self._statuses[task_id] = "pending"

        def _wrapped() -> Any:
            self._statuses[task_id] = "running"
            try:
                result = fn(*args, **kwargs)
                self._statuses[task_id] = "completed"
                return result
            except Exception:
                self._statuses[task_id] = "failed"
                raise

        self._executor.submit(_wrapped)
        return task_id

    def get_status(self, task_id: str) -> str:
        return self._statuses.get(task_id, "unknown")
