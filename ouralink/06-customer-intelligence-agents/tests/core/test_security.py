import pytest
from fastapi import HTTPException
from src.core.security import constant_time_equals, require_api_token


def test_constant_time_equals_matches():
    assert constant_time_equals("secret-token", "secret-token") is True


def test_constant_time_equals_mismatches():
    assert constant_time_equals("secret-token", "wrong-token") is False


class _FakeRequest:
    def __init__(self, headers: dict):
        self.headers = headers


def test_require_api_token_rejects_missing_header():
    with pytest.raises(HTTPException) as exc_info:
        require_api_token(_FakeRequest({}))
    assert exc_info.value.status_code == 401


def test_require_api_token_rejects_wrong_token():
    with pytest.raises(HTTPException) as exc_info:
        require_api_token(_FakeRequest({"authorization": "Bearer wrong-token"}))
    assert exc_info.value.status_code == 401


def test_require_api_token_accepts_configured_token(monkeypatch):
    from src.config import settings as settings_module

    settings_module.get_settings.cache_clear()
    monkeypatch.setenv("API_AUTH_TOKEN", "test-token-value")
    settings_module.get_settings.cache_clear()
    try:
        require_api_token(_FakeRequest({"authorization": "Bearer test-token-value"}))
    finally:
        settings_module.get_settings.cache_clear()
