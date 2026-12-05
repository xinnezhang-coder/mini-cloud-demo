"""Application configuration loaded from environment variables.

No secret is hard-coded here.  A local `.env` is optional; it is ignored by
version control so an API key can never be committed by accident.
"""
from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


def _bool(name: str, default: bool = False) -> bool:
    raw = os.getenv(name)
    if raw is None:
        return default
    return raw.strip().lower() in {"1", "true", "yes", "on"}


def _int(name: str, default: int) -> int:
    raw = os.getenv(name)
    if raw is None or not raw.strip():
        return default
    try:
        return int(raw)
    except ValueError:
        return default


def _float(name: str, default: float) -> float:
    raw = os.getenv(name)
    if raw is None or not raw.strip():
        return default
    try:
        return float(raw)
    except ValueError:
        return default


def _origins(name: str) -> tuple[str, ...]:
    raw = os.getenv(name, "*")
    values = tuple(item.strip() for item in raw.split(",") if item.strip())
    return values or ("*",)


@dataclass(frozen=True)
class Settings:
    app_name: str = "云笺 AI 服务"
    environment: str = "development"
    deepseek_api_key: str = ""
    deepseek_base_url: str = "https://api.deepseek.com"
    deepseek_model: str = "deepseek-chat"
    request_timeout: float = 60.0
    mock_mode: bool = False
    max_input_chars: int = 20000
    max_agent_message_chars: int = 4000
    max_history_messages: int = 10
    allowed_origins: tuple[str, ...] = ("*",)

    @property
    def llm_configured(self) -> bool:
        return bool(self.deepseek_api_key.strip())

    @property
    def endpoint(self) -> str:
        return self.deepseek_base_url.rstrip("/") + "/chat/completions"

    @classmethod
    def from_env(cls) -> "Settings":
        return cls(
            app_name=os.getenv("AI_APP_NAME", "云笺 AI 服务"),
            environment=os.getenv("AI_ENV", "development"),
            deepseek_api_key=os.getenv("DEEPSEEK_API_KEY", "").strip(),
            deepseek_base_url=os.getenv(
                "DEEPSEEK_BASE_URL", "https://api.deepseek.com"
            ).strip(),
            deepseek_model=os.getenv("DEEPSEEK_MODEL", "deepseek-chat").strip(),
            request_timeout=_float("AI_TIMEOUT_SECONDS", 60.0),
            mock_mode=_bool("AI_MOCK", False),
            max_input_chars=_int("AI_MAX_INPUT_CHARS", 20000),
            max_agent_message_chars=_int("AI_MAX_AGENT_MESSAGE_CHARS", 4000),
            max_history_messages=_int("AI_MAX_HISTORY_MESSAGES", 10),
            allowed_origins=_origins("ALLOWED_ORIGINS"),
        )