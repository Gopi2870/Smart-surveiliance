"""Initial foundation tests for configuration, logging, exceptions, and response schemas."""

from fastapi import FastAPI
from fastapi.testclient import TestClient

from config import settings
from exceptions import NotFoundException, register_exception_handlers
from logging_config import logger
from schemas.response import APIResponse, error_response, success_response


def test_settings_defaults():
    assert settings.app_name == "Smart Surveillance System Pro"
    assert settings.algorithm == "HS256"
    assert settings.access_token_expire_minutes > 0


def test_logger_initialized():
    assert logger.name == "smart_surveillance"


def test_api_response_helpers():
    ok = success_response(data={"id": 1}, message="Created")
    assert ok == {"success": True, "message": "Created", "data": {"id": 1}, "error": None}

    err = error_response(error="Invalid input", message="Failed")
    assert err == {"success": False, "message": "Failed", "data": None, "error": "Invalid input"}

    model = APIResponse[dict](data={"ok": True})
    assert model.success is True
    assert model.data == {"ok": True}


def test_exception_handler_integration():
    app = FastAPI()
    register_exception_handlers(app)

    @app.get("/missing")
    def missing_route():
        raise NotFoundException("Camera not found")

    client = TestClient(app)
    resp = client.get("/missing")
    assert resp.status_code == 404
    assert resp.json() == {"success": False, "error": "Camera not found"}
