"""Detection statistics aggregation utilities."""

from collections import Counter
from typing import Any, Dict, List


def compute_detection_stats(detections: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Compute total count, label distribution, and average confidence."""
    if not detections:
        return {"total": 0, "avg_confidence": 0.0, "label_counts": {}}
    counts = Counter(str(d.get("label", "unknown")) for d in detections)
    avg_conf = sum(float(d.get("confidence", 0.0)) for d in detections) / len(detections)
    return {
        "total": len(detections),
        "avg_confidence": round(avg_conf, 4),
        "label_counts": dict(counts),
    }
