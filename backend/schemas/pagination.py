"""Paginated response schema and builder utility."""

import math
from typing import Any, Generic, List, TypeVar
from pydantic import BaseModel

T = TypeVar("T")


class PaginatedResponse(BaseModel, Generic[T]):
    """Standardized paginated list response."""

    items: List[T]
    total: int
    page: int
    page_size: int
    total_pages: int


def build_paginated_response(
    items: List[Any],
    total: int,
    page: int,
    page_size: int,
) -> dict[str, Any]:
    """Construct a paginated response dictionary."""
    safe_size = max(1, page_size)
    total_pages = max(1, math.ceil(total / safe_size)) if total > 0 else 1
    return {
        "items": items,
        "total": total,
        "page": page,
        "page_size": safe_size,
        "total_pages": total_pages,
    }
