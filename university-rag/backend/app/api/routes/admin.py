"""
Admin API routes.
Protected by X-Admin-Key header.
"""

from __future__ import annotations
from typing import Annotated

from fastapi import APIRouter, Depends, File, Form, HTTPException, Security, UploadFile, status
from fastapi.security.api_key import APIKeyHeader

from app.core.config import get_settings
from app.core.logging import get_logger
from app.schemas.schemas import DocumentMetadata, DocumentUploadResponse
from app.services.ingestion import IngestionService

logger = get_logger(__name__)
router = APIRouter(prefix="/admin", tags=["Admin"])

_api_key_header = APIKeyHeader(name="X-Admin-Key", auto_error=False)


async def verify_admin_key(api_key: str = Security(_api_key_header)) -> str:
    settings = get_settings()
    if not api_key or api_key != settings.admin_api_key:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Invalid or missing admin API key",
        )
    return api_key


@router.post(
    "/upload",
    response_model=DocumentUploadResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Upload a PDF with academic metadata",
)
async def upload_document(
    file: Annotated[UploadFile, File(description="PDF file to ingest")],
    year: Annotated[int, Form(ge=1, le=6)],
    semester: Annotated[int, Form(ge=1, le=2)],
    subject: Annotated[str, Form(min_length=1, max_length=120)],
    unit: Annotated[str, Form(min_length=1, max_length=120)],
    description: Annotated[str | None, Form()] = None,
    _key: str = Security(verify_admin_key),
) -> DocumentUploadResponse:
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Only PDF files are accepted",
        )

    max_size = 50 * 1024 * 1024  # 50 MB
    pdf_bytes = await file.read()
    if len(pdf_bytes) > max_size:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail="File exceeds 50 MB limit",
        )

    metadata = DocumentMetadata(
        year=year,
        semester=semester,
        subject=subject,
        unit=unit,
        description=description,
    )

    service = IngestionService()
    try:
        result = await service.ingest(
            filename=file.filename,
            pdf_bytes=pdf_bytes,
            metadata=metadata,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        )
    except Exception as exc:
        logger.error("Ingestion failed", error=str(exc))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Ingestion pipeline failed. Check server logs.",
        )

    return result