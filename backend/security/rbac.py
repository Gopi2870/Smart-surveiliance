"""Role-based access control (RBAC) permission definitions."""

from typing import Dict, Set

ROLE_PERMISSIONS: Dict[str, Set[str]] = {
    "admin": {"cameras:write", "cameras:read", "incidents:write", "incidents:read", "users:manage"},
    "operator": {"cameras:write", "cameras:read", "incidents:write", "incidents:read"},
    "viewer": {"cameras:read", "incidents:read"},
}


def has_permission(role: str, permission: str) -> bool:
    """Return True if the given role grants the requested permission."""
    perms = ROLE_PERMISSIONS.get(role.lower(), set())
    return permission in perms
