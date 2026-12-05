"""Request schemas shared by the FastAPI endpoints."""
from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field, field_validator


class TextRequest(BaseModel):
    """Plain article text sent by the mini program."""

    model_config = ConfigDict(str_strip_whitespace=True)

    content: str = Field(
        ...,
        min_length=1,
        max_length=20000,
        description="文章正文，纯文本，最多 20000 个字符",
    )

    @field_validator("content")
    @classmethod
    def content_must_not_be_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("文章内容不能为空")
        return value


class AgentChatRequest(BaseModel):
    """One user turn in an isolated agent conversation."""

    model_config = ConfigDict(str_strip_whitespace=True)

    session_id: str = Field(
        ...,
        min_length=8,
        max_length=64,
        pattern=r"^[A-Za-z0-9_-]+$",
        description="会话标识，只允许字母、数字、下划线和短横线",
    )
    message: str = Field(
        ...,
        min_length=1,
        max_length=4000,
        description="用户这一轮发送给 AI 助手的问题",
    )

    @field_validator("message")
    @classmethod
    def message_must_not_be_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("问题不能为空")
        return value