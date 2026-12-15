"""Standardized API response schemas and helper functions."""

from typing import Any, Generic, Optional, TypeVar
from pydantic import BaseModel

T = TypeVar("T")


class APIResponse(BaseModel, Generic[T]):
    """Standard envelope for API responses."""

    success: bool = True
    message: str = "OK"
    data: Optional[T] = None
    error: Optional[str] = None


def success_response(data: Any = None, message: str = "OK") -> dict[str, Any]:
    """Build a standardized success response dictionary."""
    return {"success": True, "message": message, "data": data, "error": None}


def error_response(error: str, message: str = "Request failed") -> dict[str, Any]:
    """Build a standardized error response dictionary."""
    return {"success": False, "message": message, "data": None, "error": error}
