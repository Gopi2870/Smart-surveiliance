"""Integration tests for Phase 2 backend engineering modules."""

import time
from datetime import datetime, timedelta
import pytest
from fastapi.testclient import TestClient

from app_factory import create_app
from middleware.rate_limiter import RateLimiter
from schemas.pagination import build_paginated_response
from schemas.validation import DateRangeParams, PaginationParams
from services.task_runner import BackgroundTaskRunner


def test_app_factory_health():
    app = create_app()
    client = TestClient(app)
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "healthy"


def test_pagination_and_date_validation():
    params = PaginationParams(page=2, page_size=10)
    assert params.offset == 10

    now = datetime.utcnow()
    valid_range = DateRangeParams(start_date=now - timedelta(days=1), end_date=now)
    assert valid_range.start_date < valid_range.end_date

    with pytest.raises(ValueError):
        DateRangeParams(start_date=now, end_date=now - timedelta(days=1))


def test_paginated_response_builder():
    res = build_paginated_response(items=[1, 2], total=5, page=1, page_size=2)
    assert res["total_pages"] == 3
    assert res["items"] == [1, 2]


def test_rate_limiter():
    limiter = RateLimiter(max_requests=2, window_seconds=60)
    assert limiter.is_allowed("127.0.0.1") is True
    assert limiter.is_allowed("127.0.0.1") is True
    assert limiter.is_allowed("127.0.0.1") is False


def test_background_task_runner():
    runner = BackgroundTaskRunner(max_workers=2)
    task_id = runner.submit(lambda x: x + 1, 41)
    for _ in range(20):
        if runner.get_status(task_id) == "completed":
            break
        time.sleep(0.05)
    assert runner.get_status(task_id) == "completed"
