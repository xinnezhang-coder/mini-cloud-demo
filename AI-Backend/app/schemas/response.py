"""Response schemas returned to the mini program."""
from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class TitleResponse(BaseModel):
    success: bool = True
    titles: list[str]
    model: str
    mock: bool = False


class SummaryResponse(BaseModel):
    success: bool = True
    summary: str
    model: str
    mock: bool = False


class PolishResponse(BaseModel):
    success: bool = True
    polished: str
    model: str
    mock: bool = False


class ToolCallLog(BaseModel):
    name: str
    arguments: dict[str, Any] = Field(default_factory=dict)
    result: dict[str, Any] | None = None
    error: str | None = None
    duration_ms: int = 0


class AgentChatResponse(BaseModel):
    success: bool = True
    session_id: str
    reply: str
    tool_called: bool = False
    tool_calls: list[ToolCallLog] = Field(default_factory=list)
    history_count: int = 0
    model: str
    mock: bool = False


class ClearSessionResponse(BaseModel):
    success: bool = True
    session_id: str
    message: str


class HealthResponse(BaseModel):
    status: str
    app: str
    environment: str
    model: str
    mock_mode: bool
    llm_configured: bool
    message: str