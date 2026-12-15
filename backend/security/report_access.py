"""Secure report download path and extension validation."""

from pathlib import Path
from security.path_guard import resolve_safe_path

ALLOWED_REPORT_EXTENSIONS = {".pdf", ".csv", ".json"}


def resolve_report_file(reports_dir: str | Path, filename: str) -> Path:
    """Resolve a report filename safely within reports_dir and verify its extension."""
    target = resolve_safe_path(reports_dir, filename)
    if target.suffix.lower() not in ALLOWED_REPORT_EXTENSIONS:
        raise ValueError(f"Unsupported report file type: {target.suffix}")
    return target
