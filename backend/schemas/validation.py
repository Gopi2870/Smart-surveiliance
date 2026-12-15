"""Reusable Pydantic validation schemas for API query and payload parameters."""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, model_validator


class PaginationParams(BaseModel):
    """Validated pagination parameters."""

    page: int = Field(default=1, ge=1, description="1-based page number")
    page_size: int = Field(default=20, ge=1, le=100, description="Items per page (1-100)")

    @property
    def offset(self) -> int:
        return (self.page - 1) * self.page_size


class DateRangeParams(BaseModel):
    """Validated start/end datetime range."""

    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None

    @model_validator(mode="after")
    def validate_range(self) -> "DateRangeParams":
        if self.start_date and self.end_date and self.start_date > self.end_date:
            raise ValueError("start_date must be before or equal to end_date")
        return self
