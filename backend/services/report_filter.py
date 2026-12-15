"""Report filtering by camera ID and report type."""

from typing import Any, Dict, List, Optional


def filter_reports(
    reports: List[Dict[str, Any]],
    camera_id: Optional[int] = None,
    report_type: Optional[str] = None,
) -> List[Dict[str, Any]]:
    """Filter report metadata records by camera_id and report_type."""
    results = reports
    if camera_id is not None:
        results = [r for r in results if r.get("camera_id") == camera_id]
    if report_type:
        results = [r for r in results if str(r.get("type", "")).lower() == report_type.lower()]
    return results
