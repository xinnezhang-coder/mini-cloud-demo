from __future__ import annotations

import pytest

from app.tools.category_tool import (
    ToolArgumentError,
    execute_recommend_category,
    recommend_category,
)

QUESTION = "我写了一篇关于 Python 学习经验的文章，应该放在哪个分类？"


def test_tool_recommends_technical_category():
    result = recommend_category(
        "这篇 Python 学习笔记记录了数据分析、pandas 调试和代码实践。"
    )
    assert result["category"] == "技术学习"
    assert result["confidence"] in {"medium", "high"}
    assert "Python" in result["matched_keywords"] or "python" in [
        word.lower() for word in result["matched_keywords"]
    ]


def test_tool_arguments_are_validated():
    with pytest.raises(ToolArgumentError):
        execute_recommend_category({})
    with pytest.raises(ToolArgumentError):
        execute_recommend_category({"content": ""})
    with pytest.raises(ToolArgumentError):
        execute_recommend_category({"content": "x", "unknown": "bad"})


def test_agent_uses_real_tool_call_and_keeps_context(client):
    first = client.post(
        "/api/agent/chat",
        json={"session_id": "session-test-001", "message": QUESTION},
    )
    assert first.status_code == 200
    body = first.json()
    assert body["tool_called"] is True
    assert body["tool_calls"]
    call = body["tool_calls"][0]
    assert call["name"] == "recommend_category"
    assert call["result"]["category"] == "技术学习"
    assert "建议归入" in body["reply"]
    assert body["history_count"] == 2

    second = client.post(
        "/api/agent/chat",
        json={
            "session_id": "session-test-001",
            "message": "如果是一篇周末散步的生活随笔呢？",
        },
    )
    assert second.status_code == 200
    second_body = second.json()
    assert second_body["tool_called"] is True
    assert second_body["tool_calls"][0]["result"]["category"] == "生活随笔"
    assert second_body["history_count"] == 4


def test_sessions_are_isolated_and_can_be_cleared(client):
    one = client.post(
        "/api/agent/chat",
        json={"session_id": "session-a-001", "message": "Python 代码怎么分类？"},
    )
    two = client.post(
        "/api/agent/chat",
        json={"session_id": "session-b-001", "message": "周末散步怎么写？"},
    )
    assert one.status_code == 200
    assert two.status_code == 200

    cleared = client.delete("/api/agent/session/session-a-001")
    assert cleared.status_code == 200
    assert cleared.json()["success"] is True

    fresh_a = client.post(
        "/api/agent/chat",
        json={"session_id": "session-a-001", "message": "再来一次，数据库设计怎么分类？"},
    )
    assert fresh_a.status_code == 200
    assert fresh_a.json()["history_count"] == 2

    still_b = client.post(
        "/api/agent/chat",
        json={"session_id": "session-b-001", "message": "那旅行记录呢？"},
    )
    assert still_b.status_code == 200
    assert still_b.json()["history_count"] == 4


def test_invalid_session_and_empty_message_are_rejected(client):
    bad_session = client.post(
        "/api/agent/chat",
        json={"session_id": "bad session", "message": "你好"},
    )
    assert bad_session.status_code == 422

    empty_message = client.post(
        "/api/agent/chat",
        json={"session_id": "session-valid-001", "message": "   "},
    )
    assert empty_message.status_code == 422