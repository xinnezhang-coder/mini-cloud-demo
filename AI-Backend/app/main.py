"""FastAPI entry point for the 云笺 AI backend."""
from __future__ import annotations

import logging
from contextlib import asynccontextmanager
from typing import AsyncIterator

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api import agent, writing
from app.config import Settings
from app.schemas.response import HealthResponse
from app.services.agent_service import AgentService
from app.services.llm_service import (
    AIResponseFormatError,
    LLMConfigurationError,
    LLMService,
    LLMTimeoutError,
    LLMUpstreamError,
)
from app.services.writing_service import WritingService

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
)
logger = logging.getLogger(__name__)


def _error(status_code: int, code: str, message: str) -> JSONResponse:
    return JSONResponse(
        status_code=status_code,
        content={"success": False, "code": code, "message": message},
    )


@asynccontextmanager
async def _lifespan(app: FastAPI) -> AsyncIterator[None]:
    settings: Settings = app.state.settings
    logger.info(
        "starting %s env=%s model=%s mock=%s",
        settings.app_name,
        settings.environment,
        settings.deepseek_model,
        settings.mock_mode,
    )
    yield


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or Settings.from_env()
    app = FastAPI(
        title=settings.app_name,
        version="1.0.0",
        description="云笺博客的 AI 写作助手与分类推荐 Agent。",
        lifespan=_lifespan,
    )
    app.state.settings = settings

    origins = list(settings.allowed_origins)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=origins,
        allow_credentials=False,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    llm = LLMService(settings)
    app.state.llm_service = llm
    app.state.writing_service = WritingService(llm, settings)
    app.state.agent_service = AgentService(llm, settings)

    app.include_router(writing.router)
    app.include_router(agent.router)

    @app.get("/health", response_model=HealthResponse, tags=["系统"])
    async def health(request: Request) -> HealthResponse:
        current: Settings = request.app.state.settings
        configured = current.mock_mode or current.llm_configured
        return HealthResponse(
            status="ok" if configured else "degraded",
            app=current.app_name,
            environment=current.environment,
            model="mock" if current.mock_mode else current.deepseek_model,
            mock_mode=current.mock_mode,
            llm_configured=current.llm_configured,
            message=(
                "服务运行中，当前为本地模拟模式，不会调用真实大模型。"
                if current.mock_mode
                else (
                    "服务运行中，已配置大模型 API。"
                    if current.llm_configured
                    else "服务运行中，但未配置 DEEPSEEK_API_KEY；AI 接口会返回 503。"
                )
            ),
        )

    @app.get("/", tags=["系统"])
    async def root() -> dict[str, str]:
        return {
            "name": settings.app_name,
            "docs": "/docs",
            "health": "/health",
        }

    @app.exception_handler(RequestValidationError)
    async def handle_validation(_: Request, exc: RequestValidationError) -> JSONResponse:
        first = exc.errors()[0] if exc.errors() else {}
        location = first.get("loc") or []
        field = str(location[-1]) if location else ""
        error_type = str(first.get("type") or "")
        if field == "content":
            message = "文章内容不能为空。" if "too_short" in error_type else "文章内容不合法，最多 20000 个字符。"
        elif field == "message":
            message = "问题不能为空。" if "too_short" in error_type else "问题不合法，最多 4000 个字符。"
        elif field == "session_id":
            message = "会话标识不合法，只允许 8—64 位字母、数字、下划线和短横线。"
        else:
            message = "请求参数不合法，请检查输入。"
        return _error(422, "VALIDATION_ERROR", message)

    @app.exception_handler(LLMConfigurationError)
    async def handle_config_error(_: Request, exc: LLMConfigurationError) -> JSONResponse:
        logger.warning("llm configuration error: %s", exc)
        return _error(503, "AI_NOT_CONFIGURED", str(exc))

    @app.exception_handler(LLMTimeoutError)
    async def handle_timeout(_: Request, exc: LLMTimeoutError) -> JSONResponse:
        logger.warning("llm timeout: %s", exc)
        return _error(504, "AI_TIMEOUT", str(exc))

    @app.exception_handler(LLMUpstreamError)
    async def handle_upstream(_: Request, exc: LLMUpstreamError) -> JSONResponse:
        logger.warning("llm upstream error: %s", exc)
        return _error(502, "AI_UPSTREAM_ERROR", str(exc))

    @app.exception_handler(AIResponseFormatError)
    async def handle_format(_: Request, exc: AIResponseFormatError) -> JSONResponse:
        logger.warning("llm response format error: %s", exc)
        return _error(502, "AI_RESPONSE_FORMAT", str(exc))

    @app.exception_handler(Exception)
    async def handle_unexpected(_: Request, exc: Exception) -> JSONResponse:
        logger.exception("unexpected error: %s", exc)
        return _error(500, "INTERNAL_ERROR", "服务内部错误，请稍后重试。")

    return app


app = create_app()