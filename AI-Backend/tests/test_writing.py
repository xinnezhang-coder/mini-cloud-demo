from __future__ import annotations

ARTICLE = (
    "最近在学习 Python 的数据处理。今天用 pandas 读取一份 CSV，"
    "先检查缺失值，再按日期分组统计。过程中遇到列名带空格的问题，"
    "最后用 rename 解决。记录一下这次调试过程，也提醒自己以后先看数据结构。"
)


def test_health_reports_mock_mode(client):
    response = client.get("/health")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["mock_mode"] is True
    assert body["llm_configured"] is False
    assert "模拟" in body["message"]


def test_generate_three_title_suggestions(client):
    response = client.post("/api/ai/generate-title", json={"content": ARTICLE})
    assert response.status_code == 200
    body = response.json()
    assert body["success"] is True
    assert body["mock"] is True
    assert len(body["titles"]) == 3
    assert len(set(body["titles"])) == 3
    assert all(title.strip() for title in body["titles"])


def test_generate_summary_and_polish(client):
    summary_response = client.post(
        "/api/ai/generate-summary", json={"content": ARTICLE}
    )
    assert summary_response.status_code == 200
    summary = summary_response.json()["summary"]
    assert summary
    assert len(summary) <= 120

    polish_response = client.post("/api/ai/polish", json={"content": ARTICLE})
    assert polish_response.status_code == 200
    polished = polish_response.json()["polished"]
    assert polished
    assert "Python" in polished


def test_empty_content_is_rejected(client):
    for path in (
        "/api/ai/generate-title",
        "/api/ai/generate-summary",
        "/api/ai/polish",
    ):
        response = client.post(path, json={"content": "   "})
        assert response.status_code == 422


def test_content_longer_than_limit_is_rejected(client):
    response = client.post(
        "/api/ai/generate-title", json={"content": "长" * 20001}
    )
    assert response.status_code == 422


def test_ai_returns_503_without_key_and_without_mock(live_key_absent_client):
    health = live_key_absent_client.get("/health")
    assert health.status_code == 200
    assert health.json()["status"] == "degraded"
    assert health.json()["llm_configured"] is False

    response = live_key_absent_client.post(
        "/api/ai/generate-title", json={"content": ARTICLE}
    )
    assert response.status_code == 503
    body = response.json()
    assert body["success"] is False
    assert body["code"] == "AI_NOT_CONFIGURED"