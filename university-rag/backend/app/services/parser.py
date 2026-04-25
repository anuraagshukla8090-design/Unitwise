"""
PDF text extraction and chunking service.
Uses PyMuPDF (fitz) for extraction and a sliding-window chunker.
"""

from __future__ import annotations
import re
import uuid
from dataclasses import dataclass, field
from typing import List

import fitz  # PyMuPDF
from app.core.config import get_settings
from app.core.logging import get_logger

logger = get_logger(__name__)


@dataclass
class TextChunk:
    chunk_id: str
    text: str
    page: int | None
    document_id: str
    char_start: int
    char_end: int
    metadata: dict = field(default_factory=dict)


class PDFParser:
    """Extract structured text from PDF bytes."""

    def extract_pages(self, pdf_bytes: bytes) -> List[dict]:
        """Return list of {page_num, text} dicts."""
        pages = []
        with fitz.open(stream=pdf_bytes, filetype="pdf") as doc:
            for page_num, page in enumerate(doc, start=1):
                text = page.get_text("text").strip()
                if text:
                    pages.append({"page_num": page_num, "text": text})
        logger.debug("Extracted pages", count=len(pages))
        return pages

    def full_text(self, pdf_bytes: bytes) -> str:
        pages = self.extract_pages(pdf_bytes)
        return "\n\n".join(p["text"] for p in pages)


class TextChunker:
    """Sliding-window chunker with sentence-boundary awareness."""

    def __init__(self) -> None:
        cfg = get_settings()
        self.chunk_size = cfg.chunk_size
        self.overlap = cfg.chunk_overlap

    def _sentence_split(self, text: str) -> List[str]:
        # Split on sentence-ending punctuation followed by whitespace/newline
        sentences = re.split(r"(?<=[.!?])\s+", text)
        return [s.strip() for s in sentences if s.strip()]

    def chunk_text(
        self,
        text: str,
        document_id: str,
        page: int | None = None,
        extra_metadata: dict | None = None,
    ) -> List[TextChunk]:
        sentences = self._sentence_split(text)
        chunks: List[TextChunk] = []
        current: List[str] = []
        current_len = 0
        char_offset = 0

        for sentence in sentences:
            sent_len = len(sentence)

            if current_len + sent_len > self.chunk_size and current:
                chunk_text = " ".join(current)
                chunks.append(
                    TextChunk(
                        chunk_id=str(uuid.uuid4()),
                        text=chunk_text,
                        page=page,
                        document_id=document_id,
                        char_start=char_offset,
                        char_end=char_offset + len(chunk_text),
                        metadata=extra_metadata or {},
                    )
                )
                # Overlap: keep last N chars worth of sentences
                overlap_sentences: List[str] = []
                overlap_len = 0
                for s in reversed(current):
                    if overlap_len + len(s) > self.overlap:
                        break
                    overlap_sentences.insert(0, s)
                    overlap_len += len(s)

                char_offset += len(chunk_text) + 1
                current = overlap_sentences
                current_len = sum(len(s) for s in current)

            current.append(sentence)
            current_len += sent_len

        if current:
            chunk_text = " ".join(current)
            chunks.append(
                TextChunk(
                    chunk_id=str(uuid.uuid4()),
                    text=chunk_text,
                    page=page,
                    document_id=document_id,
                    char_start=char_offset,
                    char_end=char_offset + len(chunk_text),
                    metadata=extra_metadata or {},
                )
            )

        return chunks

    def chunk_pages(
        self,
        pages: List[dict],
        document_id: str,
        extra_metadata: dict | None = None,
    ) -> List[TextChunk]:
        all_chunks: List[TextChunk] = []
        for page_data in pages:
            chunks = self.chunk_text(
                text=page_data["text"],
                document_id=document_id,
                page=page_data["page_num"],
                extra_metadata=extra_metadata,
            )
            all_chunks.extend(chunks)
        logger.debug("Chunked document", document_id=document_id, chunks=len(all_chunks))
        return all_chunks