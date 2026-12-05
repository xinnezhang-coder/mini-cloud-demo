"""Agent conversation endpoints."""
from __future__ import annotations

from fastapi import APIRouter, Request

from app.schemas.request import AgentChatRequest
from app.schemas.response import AgentChatResponse, ClearSessionResponse

router = APIRouter(prefix="/api/agent", tags=["AI Agent"])


@router.post("/chat", response_model=AgentChatResponse)
async def chat(payload: AgentChatRequest, request: Request) -> AgentChatResponse:
    service = request.app.state.agent_service
    result = await service.chat(payload.session_id, payload.message)
    return AgentChatResponse(**result)


@router.delete("/session/{session_id}", response_model=ClearSessionResponse)
async def clear_session(session_id: str, request: Request) -> ClearSessionResponse:
    service = request.app.state.agent_service
    await service.clear(session_id)
    return ClearSessionResponse(
        session_id=session_id,
        message="会话上下文已清空。",
    )