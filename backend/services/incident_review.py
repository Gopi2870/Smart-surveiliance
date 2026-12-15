"""Incident assignment and review workflow helpers."""

from datetime import datetime, timezone
from typing import Any, Dict


def assign_incident(incident: Dict[str, Any], assignee: str) -> Dict[str, Any]:
    """Assign an incident to an operator and record timestamp."""
    if not assignee.strip():
        raise ValueError("Assignee cannot be empty")
    incident["assigned_to"] = assignee.strip()
    incident["assigned_at"] = datetime.now(timezone.utc).isoformat()
    return incident


def add_review_note(incident: Dict[str, Any], reviewer: str, note: str) -> Dict[str, Any]:
    """Attach a review note to an incident."""
    notes = incident.setdefault("review_notes", [])
    notes.append(
        {
            "reviewer": reviewer,
            "note": note,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
    )
    return incident
