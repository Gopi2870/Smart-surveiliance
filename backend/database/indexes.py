"""Recommended SQLite/SQLAlchemy index creation helper."""

from sqlalchemy import text
from sqlalchemy.engine import Engine


INDEX_STATEMENTS = [
    "CREATE INDEX IF NOT EXISTS idx_detections_timestamp ON detections (timestamp)",
    "CREATE INDEX IF NOT EXISTS idx_incidents_status ON incidents (status)",
]


def ensure_performance_indexes(engine: Engine) -> None:
    """Create performance indexes if the target tables exist."""
    with engine.begin() as conn:
        for stmt in INDEX_STATEMENTS:
            try:
                conn.execute(text(stmt))
            except Exception:
                pass
