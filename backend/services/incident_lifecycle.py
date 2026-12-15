"""Incident lifecycle state machine and transition validation."""

from typing import Dict, Set

ALLOWED_TRANSITIONS: Dict[str, Set[str]] = {
    "open": {"acknowledged", "investigating", "resolved", "dismissed"},
    "acknowledged": {"investigating", "resolved", "dismissed"},
    "investigating": {"resolved", "dismissed"},
    "resolved": set(),
    "dismissed": set(),
}


def can_transition(current_status: str, next_status: str) -> bool:
    """Return True if transitioning from current_status to next_status is valid."""
    return next_status.lower() in ALLOWED_TRANSITIONS.get(current_status.lower(), set())
