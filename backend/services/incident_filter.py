"""Incident filtering and keyword search utilities."""

from typing import Any, Dict, List, Optional


def filter_incidents(
    incidents: List[Dict[str, Any]],
    status: Optional[str] = None,
    severity: Optional[str] = None,
    query: Optional[str] = None,
) -> List[Dict[str, Any]]:
    """Filter incident dictionaries by status, severity, and text query."""
    results = incidents
    if status:
        results = [i for i in results if str(i.get("status", "")).lower() == status.lower()]
    if severity:
        results = [i for i in results if str(i.get("severity", "")).lower() == severity.lower()]
    if query:
        q = query.lower()
        results = [
            i for i in results
            if q in str(i.get("title", "")).lower() or q in str(i.get("description", "")).lower()
        ]
    return results
