"""Recording lifecycle state machine and filename generator."""

from datetime import datetime, timezone


def build_recording_filename(camera_id: int, extension: str = "mp4") -> str:
    """Generate a deterministic timestamped filename for a camera recording."""
    ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    clean_ext = extension.lstrip(".") or "mp4"
    return f"cam_{camera_id}_{ts}.{clean_ext}"
