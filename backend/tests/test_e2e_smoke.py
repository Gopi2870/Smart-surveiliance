"""End-to-end smoke test combining AI formatting, incident classification, and reporting."""

from ai.confidence_filter import filter_detections
from ai.detection_formatter import format_detection
from services.incident_classifier import classify_severity
from services.pdf_builder import build_report_summary


def test_e2e_detection_to_incident_and_report():
    raw = [
        format_detection("gun", 0.92, [10, 10, 50, 50]),
        format_detection("person", 0.15, [0, 0, 5, 5]),
    ]
    kept = filter_detections(raw)
    assert len(kept) == 1
    severity = classify_severity(kept[0]["label"], kept[0]["confidence"])
    assert severity == "critical"
    report = build_report_summary("E2E Security Report", kept)
    assert report["total_detections"] == 1
    assert report["by_label"]["gun"] == 1
