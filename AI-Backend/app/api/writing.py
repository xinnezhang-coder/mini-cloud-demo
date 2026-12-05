"""AI writing assistant endpoints."""
from __future__ import annotations

from fastapi import APIRouter, Request

from app.schemas.request import TextRequest
from app.schemas.response import PolishResponse, SummaryResponse, TitleResponse

router = APIRouter(prefix="/api/ai", tags=["AI 写作助手"])


@router.post("/generate-title", response_model=TitleResponse)
async def generate_title(payload: TextRequest, request: Request) -> TitleResponse:
    service = request.app.state.writing_service
    result = await service.generate_titles(payload.content)
    return TitleResponse(**result)


@router.post("/generate-summary", response_model=SummaryResponse)
async def generate_summary(payload: TextRequest, request: Request) -> SummaryResponse:
    service = request.app.state.writing_service
    result = await service.generate_summary(payload.content)
    return SummaryResponse(**result)


@router.post("/polish", response_model=PolishResponse)
async def polish(payload: TextRequest, request: Request) -> PolishResponse:
    service = request.app.state.writing_service
    result = await service.polish(payload.content)
    return PolishResponse(**result)