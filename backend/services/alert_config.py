"""Alert rule configuration schema."""

from dataclasses import dataclass, field
from typing import Set


@dataclass
class AlertRuleConfig:
    """Defines which labels and confidence levels trigger alerts."""

    enabled: bool = True
    min_confidence: float = 0.5
    cooldown_seconds: int = 30
    monitored_labels: Set[str] = field(default_factory=lambda: {"person", "gun", "knife", "fire"})

    def matches(self, label: str, confidence: float) -> bool:
        if not self.enabled:
            return False
        return label.lower() in self.monitored_labels and confidence >= self.min_confidence
