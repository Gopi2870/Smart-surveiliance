"""CSV and JSON export helpers for surveillance records."""

import csv
import io
import json
from typing import Any, Dict, List


def export_to_csv(records: List[Dict[str, Any]]) -> str:
    """Serialize a list of flat dictionaries to CSV text."""
    if not records:
        return ""
    output = io.StringIO()
    fieldnames = list(records[0].keys())
    writer = csv.DictWriter(output, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(records)
    return output.getvalue()


def export_to_json(records: List[Dict[str, Any]]) -> str:
    """Serialize records to formatted JSON text."""
    return json.dumps(records, indent=2, default=str)
