"""Incident severity classification based on detected object labels."""

from typing import Dict

SEVERITY_BY_LABEL: Dict[str, str] = {
    "gun": "critical",
    "knife": "critical",
    "weapon": "critical",
    "fire": "critical",
    "person": "medium",
    "car": "low",
    "truck": "low",
}


def classify_severity(label: str, confidence: float = 1.0) -> str:
    """Determine incident severity ('critical', 'high', 'medium', 'low')."""
    base = SEVERITY_BY_LABEL.get(label.lower(), "low")
    if base == "medium" and confidence >= 0.9:
        return "high"
    return base
