"""Structured PDF report metadata and summary builder."""

from datetime import datetime, timezone
from typing import Any, Dict, List


def build_report_summary(title: str, detections: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Assemble structured summary metadata for PDF report generation."""
    labels: Dict[str, int] = {}
    for det in detections:
        lbl = str(det.get("label", "unknown"))
        labels[lbl] = labels.get(lbl, 0) + 1
    return {
        "title": title,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "total_detections": len(detections),
        "by_label": labels,
    }
