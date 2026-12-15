"""Regression tests for Phase 3 AI computer vision utilities."""

import json
import pytest

from ai.benchmark import benchmark_callable
from ai.confidence_filter import filter_detections
from ai.detection_formatter import format_detection
from ai.frame_sampler import compute_stride, should_process_frame
from ai.image_preprocessor import compute_resized_dimensions
from ai.inference_errors import InferenceError, safe_infer
from ai.model_config import InferenceConfig
from ai.model_registry import ModelRegistry
from ai.result_persister import save_detection_results


def test_model_registry_caches_instance():
    reg = ModelRegistry()
    calls = 0

    def loader(path: str):
        nonlocal calls
        calls += 1
        return {"model": path}

    m1 = reg.get_or_load("yolov8n.pt", loader)
    m2 = reg.get_or_load("yolov8n.pt", loader)
    assert m1 is m2
    assert calls == 1


def test_inference_config_validation():
    cfg = InferenceConfig(confidence_threshold=0.5, iou_threshold=0.4, image_size=640)
    assert cfg.confidence_threshold == 0.5
    with pytest.raises(ValueError):
        InferenceConfig(confidence_threshold=1.5)


def test_image_preprocessor_and_frame_sampler():
    assert compute_resized_dimensions(1280, 720, max_dim=640) == (640, 360)
    assert compute_stride(30.0, 5.0) == 6
    assert should_process_frame(0, 6) is True
    assert should_process_frame(3, 6) is False


def test_confidence_filter_and_formatter():
    raw = [
        format_detection("person", 0.85, [10, 20, 100, 200]),
        format_detection("person", 0.20, [0, 0, 10, 10]),
    ]
    filtered = filter_detections(raw)
    assert len(filtered) == 1
    assert filtered[0]["label"] == "person"


def test_result_persister_and_error_wrapper(tmp_path):
    out = tmp_path / "detections.json"
    save_detection_results(str(out), [{"label": "car", "confidence": 0.9, "bbox": [1, 2, 3, 4]}])
    data = json.loads(out.read_text(encoding="utf-8"))
    assert len(data["detections"]) == 1

    with pytest.raises(InferenceError):
        safe_infer(lambda: 1 / 0)

    bench = benchmark_callable(lambda: 1 + 1, iterations=5)
    assert bench["iterations"] == 5.0
