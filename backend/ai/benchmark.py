"""Lightweight benchmarking helper for AI inference latency and throughput."""

import time
from typing import Any, Callable, Dict


def benchmark_callable(fn: Callable[..., Any], iterations: int = 10, *args: Any, **kwargs: Any) -> Dict[str, float]:
    """Measure average latency (ms) and throughput (FPS) over N iterations."""
    if iterations <= 0:
        raise ValueError("iterations must be positive")
    start = time.perf_counter()
    for _ in range(iterations):
        fn(*args, **kwargs)
    elapsed_sec = max(time.perf_counter() - start, 1e-9)
    avg_ms = (elapsed_sec / iterations) * 1000.0
    fps = iterations / elapsed_sec
    return {"iterations": float(iterations), "avg_latency_ms": round(avg_ms, 3), "fps": round(fps, 2)}
