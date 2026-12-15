"""Incident analytics breakdown by status and severity."""

from collections import Counter
from typing import Any, Dict, List


def summarize_incidents(incidents: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Return counts grouped by status and severity."""
    by_status = Counter(str(i.get("status", "unknown")).lower() for i in incidents)
    by_severity = Counter(str(i.get("severity", "unknown")).lower() for i in incidents)
    return {
        "total": len(incidents),
        "by_status": dict(by_status),
        "by_severity": dict(by_severity),
    }
