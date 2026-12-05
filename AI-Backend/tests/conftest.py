from __future__ import annotations

import os

import pytest
from fastapi.testclient import TestClient

# Keep tests offline even if a developer has a .env in the folder.
os.environ["AI_MOCK"] = "true"

from app.config import Settings  # noqa: E402
from app.main import create_app  # noqa: E402


@pytest.fixture()
def settings() -> Settings:
    return Settings(
        deepseek_api_key="",
        deepseek_base_url="https://api.deepseek.com",
        deepseek_model="deepseek-chat",
        request_timeout=5,
        mock_mode=True,
        max_input_chars=20000,
        max_history_messages=10,
        allowed_origins=("*",),
    )


@pytest.fixture()
def client(settings: Settings):
    with TestClient(create_app(settings)) as test_client:
        yield test_client


@pytest.fixture()
def live_key_absent_client():
    settings = Settings(
        deepseek_api_key="",
        mock_mode=False,
        request_timeout=2,
    )
    with TestClient(create_app(settings)) as test_client:
        yield test_client