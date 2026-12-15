"""Camera uptime and detection throughput analytics."""

from typing import Dict


def compute_camera_uptime(online_seconds: float, total_seconds: float) -> float:
    """Return uptime percentage in [0.0, 100.0]."""
    if total_seconds <= 0:
        return 0.0
    ratio = max(0.0, min(1.0, online_seconds / total_seconds))
    return round(ratio * 100.0, 2)


def camera_summary(camera_id: int, detections: int, uptime_pct: float) -> Dict[str, float | int]:
    return {"camera_id": camera_id, "detections": detections, "uptime_pct": uptime_pct}
