"""Per-class detection confidence filtering utilities."""

from typing import Any, Dict, List, Optional


DEFAULT_CLASS_THRESHOLDS: Dict[str, float] = {
    "person": 0.35,
    "car": 0.40,
    "knife": 0.45,
    "gun": 0.50,
}


def filter_detections(
    detections: List[Dict[str, Any]],
    default_threshold: float = 0.25,
    class_thresholds: Optional[Dict[str, float]] = None,
) -> List[Dict[str, Any]]:
    """Filter detection dicts by per-class or default confidence threshold."""
    thresholds = class_thresholds or DEFAULT_CLASS_THRESHOLDS
    filtered: List[Dict[str, Any]] = []
    for det in detections:
        label = str(det.get("label", "")).lower()
        conf = float(det.get("confidence", 0.0))
        min_conf = thresholds.get(label, default_threshold)
        if conf >= min_conf:
            filtered.append(det)
    return filtered
