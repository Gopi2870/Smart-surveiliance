"""Reusable SQLAlchemy query helpers for pagination and date-range filtering."""

from datetime import datetime
from typing import Any, Optional, Tuple
from sqlalchemy.orm import Query


def paginate_query(query: Query, page: int = 1, page_size: int = 20) -> Tuple[list[Any], int]:
    """Return a paginated slice of results along with total count."""
    safe_page = max(1, page)
    safe_size = max(1, min(page_size, 100))
    total = query.count()
    items = query.offset((safe_page - 1) * safe_size).limit(safe_size).all()
    return items, total


def apply_date_range(
    query: Query,
    column: Any,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
) -> Query:
    """Apply optional start and end datetime filters to a SQLAlchemy query."""
    if start_date is not None:
        query = query.filter(column >= start_date)
    if end_date is not None:
        query = query.filter(column <= end_date)
    return query
