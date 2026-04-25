"""
Document ingestion orchestration service.
Coordinates: B2 upload → PDF parse → chunk → embed → store in Chroma.
"""

from __future__ import annotations
import uuid
from typing import Any, Dict

from app.core.logging import get_logger
from app.schemas.schemas import DocumentMetadata, DocumentUploadResponse
from app.services.parser import PDFParser, TextChunker
from app.services.storage import get_b2_service
from app.services.vectorstore import get_vector_store

logger = get_logger(__name__)


class IngestionService:

    def __init__(self) -> None:
        self._parser = PDFParser()
        self._chunker = TextChunker()
        self._storage = get_b2_service()
        self._vectorstore = get_vector_store()

    async def ingest(
        self,
        filename: str,
        pdf_bytes: bytes,
        metadata: DocumentMetadata,
    ) -> DocumentUploadResponse:
        """
        Full ingestion pipeline for a single PDF.
        1. Upload raw bytes to Backblaze B2.
        2. Extract pages with PyMuPDF.
        3. Chunk pages with sliding window.
        4. Store chunks + embeddings in ChromaDB.
        """
        document_id = str(uuid.uuid4())
        b2_key = (
            f"{metadata.year}/{metadata.semester}/"
            f"{metadata.subject}/{metadata.unit}/{document_id}/{filename}"
        )

        logger.info("Ingestion started", document_id=document_id, filename=filename)

        # Step 1 – B2 upload
        b2_file_id, b2_url = await self._storage.upload_file(
            file_bytes=pdf_bytes,
            destination_name=b2_key,
            content_type="application/pdf",
        )

        # Step 2 – Parse
        pages = self._parser.extract_pages(pdf_bytes)
        if not pages:
            raise ValueError(f"No text could be extracted from {filename!r}")

        # Step 3 – Chunk with metadata enrichment
        extra_meta: Dict[str, Any] = {
            "year": metadata.year,
            "semester": metadata.semester,
            "subject": metadata.subject,
            "unit": metadata.unit,
            "filename": filename,
            "b2_file_id": b2_file_id,
            "b2_url": b2_url,
        }
        chunks = self._chunker.chunk_pages(
            pages=pages,
            document_id=document_id,
            extra_metadata=extra_meta,
        )

        # Step 4 – Embed & store
        chunks_stored = await self._vectorstore.upsert_chunks(chunks)

        logger.info(
            "Ingestion complete",
            document_id=document_id,
            chunks_stored=chunks_stored,
        )

        return DocumentUploadResponse(
            document_id=document_id,
            filename=filename,
            b2_file_id=b2_file_id,
            b2_file_url=b2_url,
            chunks_stored=chunks_stored,
            metadata=metadata,
        )

    async def delete_document(self, document_id: str, b2_file_id: str, b2_key: str) -> None:
        await self._storage.delete_file(b2_file_id, b2_key)
        await self._vectorstore.delete_by_document(document_id)
        logger.info("Document deleted", document_id=document_id)