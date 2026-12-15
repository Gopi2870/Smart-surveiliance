"""Configuration dataclass for YOLOv8 inference parameters."""

from dataclasses import dataclass
from config import settings


@dataclass(frozen=True)
class InferenceConfig:
    """Validated configuration for AI object detection inference."""

    model_path: str = settings.yolo_model_path
    confidence_threshold: float = 0.25
    iou_threshold: float = 0.45
    image_size: int = 640
    device: str = "cpu"

    def __post_init__(self) -> None:
        if not 0.0 < self.confidence_threshold <= 1.0:
            raise ValueError("confidence_threshold must be in (0.0, 1.0]")
        if not 0.0 < self.iou_threshold <= 1.0:
            raise ValueError("iou_threshold must be in (0.0, 1.0]")
        if self.image_size <= 0:
            raise ValueError("image_size must be positive")
