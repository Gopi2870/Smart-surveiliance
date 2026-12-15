"""Standardized bounding box and detection result formatting."""

from typing import Any, Dict, Sequence


def format_detection(
    label: str,
    confidence: float,
    bbox: Sequence[float],
) -> Dict[str, Any]:
    """Normalize a detection into a consistent JSON-serializable dictionary."""
    if len(bbox) != 4:
        raise ValueError("bbox must contain exactly 4 coordinates [x1, y1, x2, y2]")
    x1, y1, x2, y2 = (round(float(v), 2) for v in bbox)
    return {
        "label": str(label),
        "confidence": round(float(confidence), 4),
        "bbox": [x1, y1, x2, y2],
    }
