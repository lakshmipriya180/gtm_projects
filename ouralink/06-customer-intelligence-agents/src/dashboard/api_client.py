"""Thin HTTP client the dashboard uses to talk to the FastAPI backend. The dashboard never
queries the database directly — keeps auth/validation/rate-limiting in one place (the API)."""

import httpx
import streamlit as st

from src.config.settings import get_settings


@st.cache_resource
def _client() -> httpx.Client:
    settings = get_settings()
    return httpx.Client(
        base_url=settings.api_base_url,
        headers={"Authorization": f"Bearer {settings.api_auth_token}"},
        timeout=60.0,
    )


def api_get(path: str, params: dict | None = None) -> httpx.Response:
    return _client().get(path, params=params)


def api_post(
    path: str, json: dict | None = None, files=None, data=None, params=None
) -> httpx.Response:
    return _client().post(path, json=json, files=files, data=data, params=params)
