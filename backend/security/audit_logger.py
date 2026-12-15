"""Structured security audit logging."""

from datetime import datetime, timezone
from typing import Any, Dict, Optional
from logging_config import logger


def log_security_event(
    action: str,
    actor: str,
    resource: str,
    success: bool = True,
    details: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Emit a structured audit log entry and return the event payload."""
    event = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "action": action,
        "actor": actor,
        "resource": resource,
        "success": success,
        "details": details or {},
    }
    logger.info("AUDIT | %s", event)
    return event
