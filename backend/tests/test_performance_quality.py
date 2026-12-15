"""Tests for Phase 9 performance and quality utilities."""

import asyncio
from fastapi import FastAPI
from fastapi.testclient import TestClient

from ai.batch_scheduler import chunk_frames
from middleware.timing import TimingMiddleware
from services.concurrency_limiter import ConcurrencyLimiter
from services.memory_guard import run_gc_collect


def test_timing_middleware():
    app = FastAPI()
    app.add_middleware(TimingMiddleware)

    @app.get("/ping")
    def ping():
        return {"ok": True}

    client = TestClient(app)
    resp = client.get("/ping")
    assert resp.status_code == 200
    assert "X-Process-Time-Ms" in resp.headers


def test_batch_scheduler_and_memory_guard():
    batches = list(chunk_frames([1, 2, 3, 4, 5], batch_size=2))
    assert batches == [[1, 2], [3, 4], [5]]
    assert run_gc_collect() >= 0


def test_concurrency_limiter():
    limiter = ConcurrencyLimiter(max_concurrent=2)

    async def run():
        async with limiter.acquire():
            return "done"

    assert asyncio.run(run()) == "done"
