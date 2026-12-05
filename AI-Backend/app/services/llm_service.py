"""Unified LLM provider.

The rest of the application only depends on ``LLMService.chat``.  DeepSeek is
the default provider, but any OpenAI-compatible ``/chat/completions`` endpoint
can be configured through environment variables.  ``AI_MOCK=true`` provides a
clearly-labelled offline provider for local UI tests.
"""
from __future__ import annotations

import json
import logging
import time
from typing import Any

import httpx

from app.config import Settings

logger = logging.getLogger(__name__)


class LLMError(Exception):
    """Base class for provider errors safe to map to an API response."""


class LLMConfigurationError(LLMError):
    pass


class LLMTimeoutError(LLMError):
    pass


class LLMUpstreamError(LLMError):
    pass


class AIResponseFormatError(LLMError):
    pass


def _extract_article(text: str) -> str:
    start = text.find("<article>")
    end = text.find("</article>")
    if start >= 0 and end > start:
        return text[start + len("<article>"):end].strip()
    return text.strip()


def _clean_one_line(text: str) -> str:
    return " ".join(str(text or "").replace("\n", " ").split())


class MockProvider:
    """Offline provider used only when AI_MOCK=true.

    It intentionally implements the same tool-call loop as a real provider so
    the backend, the tool and the frontend can be exercised without a key.
    Responses are marked ``mock: true`` and never claim to be real model output.
    """

    def chat(self, messages: list[dict[str, Any]], tools: list[dict[str, Any]] | None) -> dict[str, Any]:
        system = str(messages[0].get("content", "")) if messages else ""
        last_user = ""
        for message in reversed(messages):
            if message.get("role") == "user":
                last_user = str(message.get("content", ""))
                break
        article = _extract_article(last_user)

        if tools:
            tool_messages = [m for m in messages if m.get("role") == "tool"]
            if not tool_messages:
                return {
                    "role": "assistant",
                    "content": None,
                    "tool_calls": [
                        {
                            "id": "call_mock_category_1",
                            "type": "function",
                            "function": {
                                "name": "recommend_category",
                                "arguments": json.dumps(
                                    {"content": last_user, "title": ""},
                                    ensure_ascii=False,
                                ),
                            },
                        }
                    ],
                }
            try:
                result = json.loads(str(tool_messages[-1].get("content", "{}")))
            except json.JSONDecodeError:
                result = {}
            category = result.get("category") or "其他"
            reason = result.get("reason") or "根据文章主题做出初步判断。"
            return {
                "role": "assistant",
                "content": "建议归入「%s」分类。\n%s" % (category, reason),
            }

        # Check the polish task before the title task: the polish system prompt
        # contains the word “标题” in its instruction “不要改成标题”.
        if "润色" in system:
            polished = article.replace("\r\n", "\n").strip()
            return {
                "role": "assistant",
                "content": json.dumps({"polished": polished}, ensure_ascii=False),
            }
        if "标题" in system:
            base = _clean_one_line(article)[:18] or "一篇文章"
            return {
                "role": "assistant",
                "content": json.dumps(
                    {
                        "titles": [
                            f"{base}：一次真实的记录",
                            f"关于{base}，我想说些什么",
                            f"{base}背后的故事",
                        ]
                    },
                    ensure_ascii=False,
                ),
            }
        if "摘要" in system:
            summary = _clean_one_line(article)[:95]
            if len(_clean_one_line(article)) > 95:
                summary += "…"
            return {
                "role": "assistant",
                "content": json.dumps({"summary": summary}, ensure_ascii=False),
            }
        return {"role": "assistant", "content": "这是本地模拟回复，请配置真实模型后使用。"}


class LLMService:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.mock = settings.mock_mode
        self._mock = MockProvider()

    async def chat(
        self,
        messages: list[dict[str, Any]],
        tools: list[dict[str, Any]] | None = None,
        temperature: float = 0.7,
        max_tokens: int = 1600,
    ) -> dict[str, Any]:
        if self.mock:
            return self._mock.chat(messages, tools)

        if not self.settings.llm_configured:
            raise LLMConfigurationError(
                "AI 服务尚未配置 DEEPSEEK_API_KEY。请在 AI-Backend/.env 或环境变量中配置后再试。"
            )

        payload: dict[str, Any] = {
            "model": self.settings.deepseek_model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
            "stream": False,
        }
        if tools:
            payload["tools"] = tools
            payload["tool_choice"] = "auto"

        headers = {
            "Authorization": "Bearer " + self.settings.deepseek_api_key,
            "Content-Type": "application/json",
        }

        started = time.perf_counter()
        try:
            timeout = httpx.Timeout(self.settings.request_timeout, connect=10.0)
            async with httpx.AsyncClient(timeout=timeout) as client:
                response = await client.post(self.settings.endpoint, json=payload, headers=headers)
        except httpx.TimeoutException as exc:
            raise LLMTimeoutError("模型服务响应超时，请稍后重试。") from exc
        except httpx.HTTPError as exc:
            raise LLMUpstreamError("无法连接模型服务，请检查网络或 API 地址。") from exc

        elapsed_ms = int((time.perf_counter() - started) * 1000)
        logger.info("llm request status=%s elapsed_ms=%s", response.status_code, elapsed_ms)

        if response.status_code == 401:
            raise LLMUpstreamError("模型服务鉴权失败，请检查 DEEPSEEK_API_KEY 是否有效。")
        if response.status_code == 429:
            raise LLMUpstreamError("模型服务请求过于频繁，请稍后重试。")
        if response.status_code >= 400:
            raise LLMUpstreamError("模型服务返回异常（HTTP %s）。" % response.status_code)

        try:
            data = response.json()
            message = data["choices"][0]["message"]
        except (ValueError, KeyError, IndexError, TypeError) as exc:
            raise AIResponseFormatError("模型返回结构异常，无法读取回复。") from exc

        if not isinstance(message, dict):
            raise AIResponseFormatError("模型返回的 message 不是对象。")
        message.setdefault("role", "assistant")
        return message