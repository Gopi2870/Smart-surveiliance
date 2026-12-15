"""Memory cleanup and garbage collection helpers."""

import gc


def run_gc_collect() -> int:
    """Trigger garbage collection and return number of unreachable objects freed."""
    return gc.collect()
