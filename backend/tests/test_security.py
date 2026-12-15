"""Regression tests for Phase 5 authentication and security modules."""

import pytest
from fastapi import HTTPException

from security.admin_guard import require_admin, require_permission
from security.audit_logger import log_security_event
from security.jwt_utils import create_access_token, decode_access_token
from security.password_policy import validate_password_strength
from security.path_guard import resolve_safe_path
from security.rbac import has_permission
from security.token_blacklist import TokenBlacklist
from security.upload_validator import validate_upload_file


def test_jwt_and_blacklist():
    token = create_access_token("alice", role="admin")
    payload = decode_access_token(token)
    assert payload["sub"] == "alice"
    assert payload["role"] == "admin"

    bl = TokenBlacklist()
    assert bl.is_revoked(token) is False
    bl.revoke(token)
    assert bl.is_revoked(token) is True


def test_password_policy():
    validate_password_strength("StrongPass1")
    with pytest.raises(ValueError):
        validate_password_strength("weak")


def test_rbac_and_admin_guard():
    assert has_permission("admin", "users:manage") is True
    assert has_permission("viewer", "cameras:write") is False
    require_admin("admin")
    with pytest.raises(HTTPException):
        require_admin("viewer")
    with pytest.raises(HTTPException):
        require_permission("viewer", "cameras:write")


def test_upload_and_path_guard(tmp_path):
    assert validate_upload_file("../evil/test.jpg", 1024) == "test.jpg"
    with pytest.raises(ValueError):
        validate_upload_file("script.exe", 1024)

    safe = resolve_safe_path(tmp_path, "report.pdf")
    assert safe.parent == tmp_path.resolve()
    with pytest.raises(ValueError):
        resolve_safe_path(tmp_path, "../../etc/passwd")

    event = log_security_event("login", "alice", "auth")
    assert event["action"] == "login"
