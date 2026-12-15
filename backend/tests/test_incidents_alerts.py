"""Integration tests for Phase 6 incidents, alerts, and notifications."""

from datetime import datetime, timedelta, timezone

from services.alert_config import AlertRuleConfig
from services.alert_deduplicator import AlertDeduplicator
from services.alert_dispatcher import dispatch_with_retry
from services.incident_classifier import classify_severity
from services.incident_filter import filter_incidents
from services.incident_lifecycle import can_transition
from services.incident_review import add_review_note, assign_incident
from services.notification_history import prune_old_notifications
from services.notification_manager import NotificationManager


def test_incident_lifecycle_and_classification():
    assert can_transition("open", "acknowledged") is True
    assert can_transition("resolved", "open") is False
    assert classify_severity("gun", 0.8) == "critical"
    assert classify_severity("person", 0.95) == "high"


def test_incident_filtering_and_review():
    incidents = [
        {"title": "Gate Intrusion", "description": "Person detected", "status": "open", "severity": "high"},
        {"title": "Parking Car", "description": "Car parked", "status": "resolved", "severity": "low"},
    ]
    filtered = filter_incidents(incidents, status="open", query="intrusion")
    assert len(filtered) == 1
    assign_incident(filtered[0], "operator1")
    add_review_note(filtered[0], "operator1", "Verified on cam 1")
    assert filtered[0]["assigned_to"] == "operator1"
    assert len(filtered[0]["review_notes"]) == 1


def test_alert_config_dedup_and_dispatch():
    rule = AlertRuleConfig(min_confidence=0.6)
    assert rule.matches("person", 0.7) is True
    assert rule.matches("person", 0.4) is False

    dedup = AlertDeduplicator(cooldown_sec=60.0)
    assert dedup.should_alert(1, "person") is True
    assert dedup.should_alert(1, "person") is False

    attempts = 0

    def flaky_send(_payload):
        nonlocal attempts
        attempts += 1
        return attempts >= 2

    assert dispatch_with_retry(flaky_send, {"msg": "alert"}, max_attempts=3) is True


def test_notifications_and_history():
    mgr = NotificationManager()
    n = mgr.add(1, "Alert triggered")
    assert len(mgr.list_unread(1)) == 1
    assert mgr.mark_read(n["id"]) is True
    assert len(mgr.list_unread(1)) == 0

    now = datetime.now(timezone.utc)
    items = [
        {"id": 1, "created_at": now - timedelta(days=5)},
        {"id": 2, "created_at": now - timedelta(days=45)},
    ]
    kept = prune_old_notifications(items, max_age_days=30)
    assert len(kept) == 1
