"""
Navigation API routes.
Provides discovery endpoints for the student selection flow:
  Year → Semester → Subjects → Units
"""

from __future__ import annotations
from typing import List

from fastapi import APIRouter, HTTPException, Query, status

from app.core.logging import get_logger
from app.schemas.schemas import SubjectListResponse, UnitListResponse
from app.services.vectorstore import get_vector_store

logger = get_logger(__name__)
router = APIRouter(prefix="/nav", tags=["Navigation"])


@router.get(
    "/subjects",
    response_model=SubjectListResponse,
    summary="List subjects available for a year and semester",
)
async def list_subjects(
    year: int = Query(..., ge=1, le=6),
    semester: int = Query(..., ge=1, le=2),
) -> SubjectListResponse:
    vectorstore = get_vector_store()
    try:
        subjects = await vectorstore.list_distinct_metadata(
            field="subject",
            filters={"year": year, "semester": semester},
        )
    except Exception as exc:
        logger.error("Failed to list subjects", error=str(exc))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Could not retrieve subjects",
        )

    return SubjectListResponse(year=year, semester=semester, subjects=subjects)


@router.get(
    "/units",
    response_model=UnitListResponse,
    summary="List units for a specific subject",
)
async def list_units(
    year: int = Query(..., ge=1, le=6),
    semester: int = Query(..., ge=1, le=2),
    subject: str = Query(..., min_length=1),
) -> UnitListResponse:
    vectorstore = get_vector_store()
    try:
        units = await vectorstore.list_distinct_metadata(
            field="unit",
            filters={"year": year, "semester": semester, "subject": subject},
        )
    except Exception as exc:
        logger.error("Failed to list units", error=str(exc))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Could not retrieve units",
        )

    return UnitListResponse(
        year=year, semester=semester, subject=subject, units=units
    )