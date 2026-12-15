"""Validation helpers for camera stream sources and configuration."""

from urllib.parse import urlparse


ALLOWED_SCHEMES = {"rtsp", "rtsps", "http", "https"}


def validate_camera_source(source: str) -> str:
    """Validate that a camera source is a webcam index or supported stream URL."""
    cleaned = source.strip()
    if not cleaned:
        raise ValueError("Camera source cannot be empty")
    if cleaned.isdigit():
        return cleaned
    parsed = urlparse(cleaned)
    if parsed.scheme.lower() not in ALLOWED_SCHEMES or not parsed.netloc:
        raise ValueError(f"Unsupported camera source: {source}")
    return cleaned
