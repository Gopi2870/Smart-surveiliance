"""Frame sampling utilities for efficient video inference."""


def compute_stride(source_fps: float, target_fps: float = 5.0) -> int:
    """Calculate frame stride to sample video at approximately target_fps."""
    if source_fps <= 0 or target_fps <= 0:
        return 1
    return max(1, int(round(source_fps / target_fps)))


def should_process_frame(frame_index: int, stride: int) -> bool:
    """Return True if the given 0-based frame index should be processed."""
    if stride <= 1:
        return True
    return frame_index % stride == 0
