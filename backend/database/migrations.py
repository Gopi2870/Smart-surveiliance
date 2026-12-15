"""Lightweight database schema initialization and migration runner."""

from sqlalchemy.engine import Engine
from database import Base


def ensure_tables_created(engine: Engine) -> None:
    """Create all SQLAlchemy-defined tables if they do not exist."""
    Base.metadata.create_all(bind=engine)
