"""Centralized backend configuration loaded from environment variables."""

import os
from dataclasses import dataclass, field
from typing import List


def _parse_cors_origins(raw: str) -> List[str]:
    return [origin.strip() for origin in raw.split(",") if origin.strip()]


@dataclass(frozen=True)
class Settings:
    """Application settings with environment variable overrides."""

    app_name: str = os.getenv("APP_NAME", "Smart Surveillance System Pro")
    app_version: str = os.getenv("APP_VERSION", "1.0.0")
    database_url: str = os.getenv("DATABASE_URL", "sqlite:///./sql_app.db")
    secret_key: str = os.getenv("SECRET_KEY", "supersecretkey-change-in-production")
    algorithm: str = os.getenv("ALGORITHM", "HS256")
    access_token_expire_minutes: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60"))
    cors_origins: List[str] = field(
        default_factory=lambda: _parse_cors_origins(
            os.getenv("CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173")
        )
    )
    yolo_model_path: str = os.getenv("YOLO_MODEL_PATH", "yolov8n.pt")
    upload_dir: str = os.getenv("UPLOAD_DIR", "uploads")
    reports_dir: str = os.getenv("REPORTS_DIR", "reports")
    log_level: str = os.getenv("LOG_LEVEL", "INFO")


settings = Settings()
