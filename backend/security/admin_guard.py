"""Admin and permission enforcement helpers for FastAPI routes."""

from fastapi import HTTPException, status
from security.rbac import has_permission


def require_admin(role: str) -> None:
    """Raise 403 Forbidden if the user's role is not admin."""
    if role.lower() != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin privileges required",
        )


def require_permission(role: str, permission: str) -> None:
    """Raise 403 Forbidden if the user's role lacks the required permission."""
    if not has_permission(role, permission):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Missing required permission: {permission}",
        )
