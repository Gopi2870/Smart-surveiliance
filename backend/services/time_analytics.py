"""Time-bucketed analytics for detections and incidents."""

from collections import Counter
from datetime import datetime
from typing import Any, Dict, List


def group_by_hour(records: List[Dict[str, Any]], timestamp_key: str = "timestamp") -> Dict[int, int]:
    """Group records by UTC hour (0-23)."""
    counts: Counter[int] = Counter()
    for rec in records:
        ts = rec.get(timestamp_key)
        if isinstance(ts, datetime):
            counts[ts.hour] += 1
    return dict(sorted(counts.items()))
