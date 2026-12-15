"""Path traversal protection for media and report file access."""

from pathlib import Path


def resolve_safe_path(base_dir: str | Path, requested_path: str) -> Path:
    """Resolve requested_path within base_dir, raising ValueError on traversal."""
    base = Path(base_dir).resolve()
    target = (base / requested_path).resolve()
    if base not in target.parents and target != base:
        raise ValueError("Path traversal detected")
    return target
