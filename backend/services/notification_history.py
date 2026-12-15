"""Notification history retention and pruning utilities."""

from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List


def prune_old_notifications(
    notifications: List[Dict[str, Any]],
    max_age_days: int = 30,
) -> List[Dict[str, Any]]:
    """Keep only notifications newer than max_age_days."""
    cutoff = datetime.now(timezone.utc) - timedelta(days=max_age_days)
    kept: List[Dict[str, Any]] = []
    for item in notifications:
        ts = item.get("created_at")
        if isinstance(ts, datetime) and ts >= cutoff:
            kept.append(item)
    return kept
