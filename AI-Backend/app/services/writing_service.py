"""AI writing assistant domain service: titles, summary and polishing."""
from __future__ import annotations

import json
import re
from typing import Any

from app.config import Settings
from app.services import prompt_service
from app.services.llm_service import (
    AIResponseFormatError,
    LLMService,
)


def _strip_code_fence(text: str) -> str:
    value = str(text or "").strip()
    if value.startswith("```"):
        value = re.sub(r"^```(?:json)?\s*", "", value, flags=re.IGNORECASE)
        value = re.sub(r"\s*```$", "", value)
    return value.strip()


def extract_json(text: str) -> Any:
    """Parse a JSON object even if a model wrapped it in a code fence."""
    value = _strip_code_fence(text)
    try:
        return json.loads(value)
    except json.JSONDecodeError:
        pass
    start = value.find("{")
    end = value.rfind("}")
    if start >= 0 and end > start:
        try:
            return json.loads(value[start:end + 1])
        except json.JSONDecodeError:
            pass
    raise AIResponseFormatError("模型返回的不是有效 JSON，请重试。")


def _clean_title(value: str) -> str:
    title = re.sub(r"^[\s\d\-*#、.．)）]+", "", str(value or "")).strip()
    title = title.strip("“”\"'《》")
    return " ".join(title.split())


class WritingService:
    def __init__(self, llm: LLMService, settings: Settings):
        self.llm = llm
        self.settings = settings

    @property
    def model(self) -> str:
        return "mock" if self.llm.mock else self.settings.deepseek_model

    @property
    def mock(self) -> bool:
        return self.llm.mock

    async def generate_titles(self, content: str) -> dict[str, Any]:
        message = await self.llm.chat(
            prompt_service.title_messages(content),
            temperature=0.8,
            max_tokens=500,
        )
        data = extract_json(message.get("content", ""))
        raw_titles = data.get("titles") if isinstance(data, dict) else data
        if not isinstance(raw_titles, list):
            raise AIResponseFormatError("模型没有返回标题数组。")

        titles: list[str] = []
        for item in raw_titles:
            title = _clean_title(item)
            if title and title not in titles:
                titles.append(title[:60])
            if len(titles) == 3:
                break
        if len(titles) < 3:
            raise AIResponseFormatError("模型返回的标题不足 3 个，请重试。")
        return {"titles": titles, "model": self.model, "mock": self.mock}

    async def generate_summary(self, content: str) -> dict[str, Any]:
        message = await self.llm.chat(
            prompt_service.summary_messages(content),
            temperature=0.5,
            max_tokens=400,
        )
        data = extract_json(message.get("content", ""))
        summary = data.get("summary") if isinstance(data, dict) else data
        if not isinstance(summary, str):
            raise AIResponseFormatError("模型没有返回摘要文本。")
        summary = " ".join(summary.replace("\n", " ").split()).strip("“”\"'")
        summary = re.sub(r"^(摘要|文章摘要)[：:]\s*", "", summary)
        if not summary:
            raise AIResponseFormatError("模型返回了空摘要，请重试。")
        # Keep the existing posts.summary limit.  120 is a hard upper bound;
        # the prompt asks the model for the preferred 50--100 range.
        return {"summary": summary[:120], "model": self.model, "mock": self.mock}

    async def polish(self, content: str) -> dict[str, Any]:
        message = await self.llm.chat(
            prompt_service.polish_messages(content),
            temperature=0.4,
            max_tokens=4000,
        )
        data = extract_json(message.get("content", ""))
        polished = data.get("polished") if isinstance(data, dict) else data
        if not isinstance(polished, str) or not polished.strip():
            raise AIResponseFormatError("模型没有返回润色后的正文。")
        polished = polished.strip()
        if len(polished) > self.settings.max_input_chars:
            raise AIResponseFormatError("润色结果超过正文长度限制，请缩短文章后重试。")
        return {"polished": polished, "model": self.model, "mock": self.mock}