"""Custom exceptions and safe execution wrapper for AI inference."""

from typing import Any, Callable, TypeVar

T = TypeVar("T")


class InferenceError(RuntimeError):
    """Raised when AI model loading or inference fails."""


def safe_infer(fn: Callable[..., T], *args: Any, **kwargs: Any) -> T:
    """Execute an inference callable and wrap unexpected errors in InferenceError."""
    try:
        return fn(*args, **kwargs)
    except InferenceError:
        raise
    except Exception as exc:
        raise InferenceError(f"AI inference failed: {exc}") from exc
