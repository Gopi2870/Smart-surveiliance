"""Persistence helper for saving detection results to JSON."""

import json
from pathlib import Path
from typing import Any, Dict, List


def save_detection_results(output_path: str, detections: List[Dict[str, Any]]) -> Path:
    """Write formatted detection results to a JSON file."""
    target = Path(output_path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps({"detections": detections}, indent=2), encoding="utf-8")
    return target
