"""Image preprocessing utilities for optimized YOLO inference."""

from typing import Tuple


def compute_resized_dimensions(
    width: int,
    height: int,
    max_dim: int = 640,
) -> Tuple[int, int]:
    """Compute aspect-ratio-preserving dimensions capped at max_dim."""
    if width <= 0 or height <= 0:
        raise ValueError("Image dimensions must be positive")
    if max(width, height) <= max_dim:
        return width, height
    scale = max_dim / float(max(width, height))
    return max(1, int(round(width * scale))), max(1, int(round(height * scale)))
