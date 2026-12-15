"""Secure file upload validation for images and videos."""

from pathlib import Path
from typing import Set

ALLOWED_IMAGE_EXTENSIONS: Set[str] = {".jpg", ".jpeg", ".png", ".webp"}
ALLOWED_VIDEO_EXTENSIONS: Set[str] = {".mp4", ".avi", ".mov", ".mkv"}
MAX_UPLOAD_BYTES = 100 * 1024 * 1024  # 100 MB


def validate_upload_file(filename: str, size_bytes: int, allow_video: bool = True) -> str:
    """Validate file extension and size; return sanitized basename."""
    if not filename:
        raise ValueError("Filename cannot be empty")
    safe_name = Path(filename).name
    ext = Path(safe_name).suffix.lower()
    allowed = ALLOWED_IMAGE_EXTENSIONS | (ALLOWED_VIDEO_EXTENSIONS if allow_video else set())
    if ext not in allowed:
        raise ValueError(f"Unsupported file extension: {ext}")
    if size_bytes <= 0 or size_bytes > MAX_UPLOAD_BYTES:
        raise ValueError("File size exceeds allowed limits")
    return safe_name
