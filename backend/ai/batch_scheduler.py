"""Batching helper for grouping frames for efficient AI inference."""

from typing import Iterator, List, TypeVar

T = TypeVar("T")


def chunk_frames(frames: List[T], batch_size: int = 8) -> Iterator[List[T]]:
    """Yield fixed-size batches of frames for inference."""
    size = max(1, batch_size)
    for i in range(0, len(frames), size):
        yield frames[i : i + size]
