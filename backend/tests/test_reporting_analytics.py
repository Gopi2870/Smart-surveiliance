"""Regression tests for Phase 7 reporting and analytics modules."""

from datetime import datetime, timezone
import pytest

from security.report_access import resolve_report_file
from services.camera_analytics import camera_summary, compute_camera_uptime
from services.dashboard_metrics import MetricsCache
from services.detection_stats import compute_detection_stats
from services.export_service import export_to_csv, export_to_json
from services.incident_analytics import summarize_incidents
from services.pdf_builder import build_report_summary
from services.report_filter import filter_reports
from services.time_analytics import group_by_hour


def test_pdf_summary_and_detection_stats():
    dets = [{"label": "person", "confidence": 0.8}, {"label": "car", "confidence": 0.6}]
    summary = build_report_summary("Daily Report", dets)
    assert summary["total_detections"] == 2
    stats = compute_detection_stats(dets)
    assert stats["avg_confidence"] == 0.7


def test_incident_and_time_analytics():
    incidents = [{"status": "open", "severity": "high"}, {"status": "resolved", "severity": "low"}]
    summary = summarize_incidents(incidents)
    assert summary["by_status"]["open"] == 1

    ts = datetime(2026, 1, 1, 14, 0, tzinfo=timezone.utc)
    hourly = group_by_hour([{"timestamp": ts}, {"timestamp": ts}])
    assert hourly[14] == 2


def test_metrics_cache_and_camera_analytics():
    calls = 0

    def compute():
        nonlocal calls
        calls += 1
        return {"total": 10}

    cache = MetricsCache(ttl_seconds=60.0)
    assert cache.get_or_compute(compute)["total"] == 10
    assert cache.get_or_compute(compute)["total"] == 10
    assert calls == 1

    uptime = compute_camera_uptime(90, 100)
    assert camera_summary(1, 5, uptime)["uptime_pct"] == 90.0


def test_report_filter_security_and_export(tmp_path):
    reports = [{"camera_id": 1, "type": "pdf"}, {"camera_id": 2, "type": "csv"}]
    assert len(filter_reports(reports, camera_id=1)) == 1

    safe_pdf = resolve_report_file(tmp_path, "summary.pdf")
    assert safe_pdf.name == "summary.pdf"
    with pytest.raises(ValueError):
        resolve_report_file(tmp_path, "evil.exe")

    csv_text = export_to_csv([{"id": 1, "label": "person"}])
    assert "id,label" in csv_text
    assert '"id": 1' in export_to_json([{"id": 1}])
