"""
University RAG  FastAPI Application Entry Point
"""

from contextlib import asynccontextmanager
from typing import AsyncIterator

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.core.config import get_settings
from app.core.logging import get_logger, setup_logging
from app.api.routes import admin, chat, nav, health


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    setup_logging()
    logger = get_logger("startup")
    logger.info("University RAG API starting up…")
    # Warm up vector store connection
    from app.services.vectorstore import get_vector_store
    get_vector_store()
    yield
    logger.info("University RAG API shutting down…")
    from app.services.llm import get_grok_service
    await get_grok_service().aclose()


settings = get_settings()

app = FastAPI(
    title="University RAG API",
    description=(
        "Retrieval-Augmented Generation system for university course materials. "
        "Supports PDF ingestion, semantic search, and Grok-powered Q&A."
    ),
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

# ── CORS ─────────────────────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Global exception handler ─────────────────────────────────────────────────
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    logger = get_logger("exception_handler")
    logger.error("Unhandled exception", path=str(request.url), error=str(exc))
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error. Please try again later."},
    )

# ── Routers ──────────────────────────────────────────────────────────────────
app.include_router(health.router)
app.include_router(admin.router, prefix="/api/v1")
app.include_router(chat.router, prefix="/api/v1")
app.include_router(nav.router, prefix="/api/v1")