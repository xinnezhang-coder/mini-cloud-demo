"""A small but real tool-calling agent with isolated in-memory sessions."""
from __future__ import annotations

import asyncio
import json
import logging
import time
import uuid
from typing import Any

from app.config import Settings
from app.services import prompt_service
from app.services.llm_service import LLMService, LLMUpstreamError
from app.tools.category_tool import (
    CATEGORY_TOOL_SPEC,
    ToolArgumentError,
    execute_recommend_category,
)

logger = logging.getLogger(__name__)

_TOOL_REGISTRY = {
    "recommend_category": execute_recommend_category,
}
_MAX_TOOL_ROUNDS = 3


class AgentService:
    """Session store plus the model -> tool -> model loop.

    Sessions are in-memory by design for this course project.  They are
    isolated by session_id and bounded to ``max_history_messages``.  A
    multi-worker deployment would need a shared store; this limitation is
    documented in README.
    """

    def __init__(self, llm: LLMService, settings: Settings):
        self.llm = llm
        self.settings = settings
        self._sessions: dict[str, list[dict[str, str]]] = {}
        self._lock = asyncio.Lock()

    @property
    def model(self) -> str:
        return "mock" if self.llm.mock else self.settings.deepseek_model

    @property
    def mock(self) -> bool:
        return self.llm.mock

    async def history_count(self, session_id: str) -> int:
        async with self._lock:
            return len(self._sessions.get(session_id, []))

    async def clear(self, session_id: str) -> bool:
        async with self._lock:
            return self._sessions.pop(session_id, None) is not None

    def _trim_history(self, history: list[dict[str, str]]) -> list[dict[str, str]]:
        limit = max(2, self.settings.max_history_messages)
        trimmed = history[-limit:]
        # A conversation should start with a user message.  If the cut points
        # at an assistant reply, drop it rather than keeping a dangling reply.
        while trimmed and trimmed[0].get("role") != "user":
            trimmed = trimmed[1:]
        return trimmed

    def _parse_arguments(self, raw: Any) -> dict[str, Any]:
        if isinstance(raw, dict):
            return raw
        if isinstance(raw, str):
            try:
                value = json.loads(raw)
            except json.JSONDecodeError as exc:
                raise ToolArgumentError("工具参数不是合法 JSON") from exc
            if not isinstance(value, dict):
                raise ToolArgumentError("工具参数必须是 JSON 对象")
            return value
        raise ToolArgumentError("工具参数类型不正确")

    async def chat(self, session_id: str, message: str) -> dict[str, Any]:
        async with self._lock:
            history = list(self._sessions.get(session_id, []))

        messages: list[dict[str, Any]] = [
            {"role": "system", "content": prompt_service.AGENT_SYSTEM_PROMPT},
            *history,
            {"role": "user", "content": message},
        ]
        logs: list[dict[str, Any]] = []
        final_text = ""
        rounds = 0

        for _ in range(_MAX_TOOL_ROUNDS):
            rounds += 1
            assistant = await self.llm.chat(
                messages,
                tools=[CATEGORY_TOOL_SPEC],
                temperature=0.2,
                max_tokens=1000,
            )
            tool_calls = assistant.get("tool_calls") or []
            if not tool_calls:
                final_text = str(assistant.get("content") or "").strip()
                break

            # Preserve the assistant tool-call message for the provider's
            # second turn.  DeepSeek/OpenAI-compatible APIs require this.
            messages.append(
                {
                    "role": "assistant",
                    "content": assistant.get("content"),
                    "tool_calls": tool_calls,
                }
            )

            for call in tool_calls:
                call_id = str(call.get("id") or "call_" + uuid.uuid4().hex[:12])
                function = call.get("function") or {}
                name = str(function.get("name") or "")
                raw_arguments = function.get("arguments")
                started = time.perf_counter()
                arguments: dict[str, Any] = {}

                try:
                    arguments = self._parse_arguments(raw_arguments)
                    tool = _TOOL_REGISTRY.get(name)
                    if tool is None:
                        raise ToolArgumentError("未知工具：%s" % (name or "(empty)"))
                    result = tool(arguments)
                    log = {
                        "name": name,
                        "arguments": arguments,
                        "result": result,
                        "error": None,
                        "duration_ms": int((time.perf_counter() - started) * 1000),
                    }
                    logger.info(
                        "agent tool ok session=%s tool=%s category=%s",
                        session_id,
                        name,
                        result.get("category"),
                    )
                except Exception as exc:
                    # Convert validation/tool failures into a tool message so
                    # the model can explain or retry instead of crashing the
                    # whole conversation.  No stack trace is sent to the UI.
                    message_text = str(exc) or "工具执行失败"
                    result = {"error": message_text}
                    log = {
                        "name": name,
                        "arguments": arguments if arguments else {"raw": str(raw_arguments)},
                        "result": result,
                        "error": message_text,
                        "duration_ms": int((time.perf_counter() - started) * 1000),
                    }
                    logger.warning(
                        "agent tool failed session=%s tool=%s error=%s",
                        session_id,
                        name,
                        message_text,
                    )

                logs.append(log)
                messages.append(
                    {
                        "role": "tool",
                        "tool_call_id": call_id,
                        "content": json.dumps(result, ensure_ascii=False),
                    }
                )

        if not final_text:
            # If the model kept calling tools, make one final pass without
            # tools, but still never execute an unknown tool automatically.
            assistant = await self.llm.chat(messages, tools=None, temperature=0.2)
            final_text = str(assistant.get("content") or "").strip()

        if not final_text:
            raise LLMUpstreamError("模型没有生成最终回复，请稍后重试。")

        async with self._lock:
            history = list(self._sessions.get(session_id, []))
            history.extend(
                [
                    {"role": "user", "content": message},
                    {"role": "assistant", "content": final_text},
                ]
            )
            self._sessions[session_id] = self._trim_history(history)
            history_count = len(self._sessions[session_id])

        return {
            "session_id": session_id,
            "reply": final_text,
            "tool_called": bool(logs),
            "tool_calls": logs,
            "history_count": history_count,
            "model": self.model,
            "mock": self.mock,
        }