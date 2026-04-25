"""
Pydantic schemas for request/response validation.
"""

from __future__ import annotations
from typing import List, Optional
from pydantic import BaseModel, Field


# ── Document / Metadata ──────────────────────────────────────────────────────

class DocumentMetadata(BaseModel):
    year: int = Field(..., ge=1, le=6, description="Academic year (1–6)")
    semester: int = Field(..., ge=1, le=2, description="Semester (1 or 2)")
    subject: str = Field(..., min_length=1, max_length=120)
    unit: str = Field(..., min_length=1, max_length=120)
    description: Optional[str] = None


class DocumentUploadResponse(BaseModel):
    document_id: str
    filename: str
    b2_file_id: str
    b2_file_url: str
    chunks_stored: int
    metadata: DocumentMetadata


class DocumentRecord(BaseModel):
    document_id: str
    filename: str
    b2_file_url: str
    metadata: DocumentMetadata
    chunk_count: int


# ── Navigation Helpers ────────────────────────────────────────────────────────

class SubjectListResponse(BaseModel):
    year: int
    semester: int
    subjects: List[str]


class UnitListResponse(BaseModel):
    year: int
    semester: int
    subject: str
    units: List[str]


# ── Chat ──────────────────────────────────────────────────────────────────────

class ChatMessage(BaseModel):
    role: str = Field(..., pattern="^(user|assistant|system)$")
    content: str


class ChatRequest(BaseModel):
    year: int = Field(..., ge=1, le=6)
    semester: int = Field(..., ge=1, le=2)
    subject: str
    unit: str
    question: str = Field(..., min_length=1, max_length=2000)
    history: List[ChatMessage] = Field(default_factory=list)
    top_k: int = Field(default=5, ge=1, le=20)


class SourceChunk(BaseModel):
    chunk_id: str
    text: str
    document_id: str
    filename: str
    page: Optional[int] = None
    score: float


class ChatResponse(BaseModel):
    answer: str
    sources: List[SourceChunk]
    model: str


# ── Health ────────────────────────────────────────────────────────────────────

class HealthResponse(BaseModel):
    status: str
    services: dict