"""Health check endpoint."""

from fastapi import APIRouter
from app.schemas.schemas import HealthResponse
from app.services.vectorstore import get_vector_store

router = APIRouter(tags=["Health"])


@router.get("/health", response_model=HealthResponse, summary="Service health")
async def health() -> HealthResponse:
    services: dict = {}

    try:
        vs = get_vector_store()
        col = vs._get_collection()
        services["chromadb"] = {"status": "ok", "count": col.count()}
    except Exception as exc:
        services["chromadb"] = {"status": "error", "detail": str(exc)}

    all_ok = all(v.get("status") == "ok" for v in services.values())
    return HealthResponse(
        status="ok" if all_ok else "degraded",
        services=services,
    )