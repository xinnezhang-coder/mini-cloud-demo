"""The single real tool exposed to the model.

The tool is deliberately deterministic and side-effect free.  It does not
execute model-generated code and it cannot access the database or filesystem.
"""
from __future__ import annotations

from typing import Any

from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator

CATEGORY_NAMES = ("技术学习", "生活随笔", "学习笔记", "其他")

# A small, explainable keyword table used by the tool.  The model decides
# whether/when to call the tool; this table only computes a recommendation.
CATEGORY_KEYWORDS: dict[str, tuple[str, ...]] = {
    "技术学习": (
        "python", "java", "javascript", "typescript", "代码", "编程", "开发",
        "算法", "数据结构", "数据库", "小程序", "云开发", "前端", "后端",
        "api", "框架", "组件", "bug", "调试", "部署", "github", "技术",
        "项目", "性能", "接口", "工具", "vscode", "sql", "fastapi", "deepseek",
    ),
    "生活随笔": (
        "生活", "心情", "日常", "旅行", "朋友", "家人", "周末", "阳光",
        "咖啡", "散步", "感受", "城市", "电影", "音乐", "美食", "天气",
        "睡眠", "情绪", "生日", "假期", "街道", "早餐",
    ),
    "学习笔记": (
        "学习", "笔记", "课程", "复习", "考试", "总结", "知识", "阅读",
        "读书", "课堂", "老师", "作业", "原理", "概念", "教材", "实验",
        "论文", "推导", "练习", "章节",
    ),
}

CATEGORY_TOOL_SPEC: dict[str, Any] = {
    "type": "function",
    "function": {
        "name": "recommend_category",
        "description": (
            "根据文章内容推荐云笺博客的四个分类之一。"
            "当用户询问文章应该放在哪个分类时调用。"
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "content": {
                    "type": "string",
                    "description": "文章正文或用户提供的文章内容，不超过 5000 字。",
                },
                "title": {
                    "type": "string",
                    "description": "文章标题，可选。",
                },
            },
            "required": ["content"],
            "additionalProperties": False,
        },
    },
}


class RecommendCategoryArgs(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    content: str = Field(..., min_length=1, max_length=5000)
    title: str = Field(default="", max_length=100)

    @field_validator("content")
    @classmethod
    def content_not_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("content 不能为空")
        return value


class ToolArgumentError(ValueError):
    """Raised when a model-generated tool argument set is invalid."""


def _count_keyword(text: str, keyword: str) -> int:
    # Count keyword occurrences without regex escaping surprises.
    return text.lower().count(keyword.lower())


def recommend_category(content: str, title: str = "") -> dict[str, Any]:
    """Recommend one of the four blog categories using an explainable score."""
    text = (content or "").strip()
    title_text = (title or "").strip()
    if not text:
        raise ToolArgumentError("文章内容不能为空")

    scores: dict[str, int] = {name: 0 for name in CATEGORY_NAMES}
    matched: dict[str, list[str]] = {name: [] for name in CATEGORY_NAMES}

    for category, keywords in CATEGORY_KEYWORDS.items():
        for keyword in keywords:
            count = _count_keyword(text, keyword)
            if title_text and _count_keyword(title_text, keyword):
                count += 2  # title is a particularly strong signal
            if count:
                scores[category] += count
                matched[category].append(keyword)

    # Stable tie order: technical, study, life, other.
    best = max(CATEGORY_NAMES, key=lambda name: (scores[name], -CATEGORY_NAMES.index(name)))
    if scores[best] == 0:
        best = "其他"

    hits = matched.get(best, [])
    if hits:
        shown = "、".join(f"「{word}」" for word in hits[:4])
        reason = f"文章中出现{shown}等与「{best}」相关的表达，因此更接近该分类。"
    else:
        reason = "没有发现足够明确的主题关键词，建议先归入「其他」，发布前再按文章重点调整。"

    if scores[best] >= 4:
        confidence = "high"
    elif scores[best] >= 2:
        confidence = "medium"
    else:
        confidence = "low"

    return {
        "category": best,
        "reason": reason,
        "confidence": confidence,
        "matched_keywords": hits[:8],
        "scores": scores,
    }


def execute_recommend_category(arguments: dict[str, Any]) -> dict[str, Any]:
    """Validate model arguments before touching the domain function."""
    try:
        parsed = RecommendCategoryArgs.model_validate(arguments or {})
    except ValidationError as exc:
        raise ToolArgumentError(f"工具参数校验失败：{exc.errors()[0]['msg']}") from exc
    return recommend_category(parsed.content, parsed.title)