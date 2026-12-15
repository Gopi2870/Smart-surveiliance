"""Integration tests for Phase 4 live surveillance modules."""

import pytest

from ai.camera_health import CameraHealthMonitor
from ai.camera_registry import CameraRegistry
from ai.frame_buffer import LatestFrameBuffer
from ai.mjpeg_encoder import format_mjpeg_frame
from ai.reconnection_policy import ReconnectionPolicy
from ai.resource_pool import StreamResourcePool
from schemas.camera_validation import validate_camera_source
from services.recording_lifecycle import build_recording_filename


def test_camera_registry_and_health():
    reg = CameraRegistry()
    reg.register(1, "0", "Front Gate")
    assert len(reg.list_active()) == 1
    assert reg.unregister(1) is True

    monitor = CameraHealthMonitor(timeout_seconds=10.0)
    assert monitor.is_online(1) is False
    monitor.record_heartbeat(1)
    assert monitor.is_online(1) is True


def test_camera_source_validation():
    assert validate_camera_source("0") == "0"
    assert validate_camera_source("rtsp://192.168.1.10/stream") == "rtsp://192.168.1.10/stream"
    with pytest.raises(ValueError):
        validate_camera_source("ftp://invalid")


def test_frame_buffer_and_mjpeg():
    buf = LatestFrameBuffer()
    buf.put(b"frame1")
    buf.put(b"frame2")
    assert buf.get() == b"frame2"

    mjpeg = format_mjpeg_frame(b"abc")
    assert b"--frame" in mjpeg
    assert b"Content-Length: 3" in mjpeg


def test_reconnection_and_resource_pool():
    policy = ReconnectionPolicy(base_delay=1.0, max_delay=4.0, max_retries=3)
    assert policy.next_delay(1) == 1.0
    assert policy.next_delay(3) == 4.0
    assert policy.should_retry(4) is False

    pool = StreamResourcePool(max_streams=1)
    assert pool.acquire(1) is True
    assert pool.acquire(2) is False
    pool.release(1)
    assert pool.acquire(2) is True

    fname = build_recording_filename(2, "mp4")
    assert fname.startswith("cam_2_") and fname.endswith(".mp4")
