"""
ChromaDB vector store service.
Manages embeddings, upserts, queries, and metadata filtering.
"""

from __future__ import annotations
import asyncio
from functools import lru_cache
from typing import Any, Dict, List, Optional

import chromadb
from chromadb.utils import embedding_functions
from app.core.config import get_settings
from app.core.logging import get_logger
from app.services.parser import TextChunk

logger = get_logger(__name__)


class VectorStoreService:
    """ChromaDB-backed semantic vector store."""

    def __init__(self) -> None:
        self._settings = get_settings()
        self._client: chromadb.PersistentClient | None = None
        self._collection: chromadb.Collection | None = None
        self._ef: embedding_functions.SentenceTransformerEmbeddingFunction | None = None

    def _get_client(self) -> chromadb.PersistentClient:
        if self._client is None:
            self._client = chromadb.PersistentClient(
                path=self._settings.chroma_persist_dir
            )
            logger.info("ChromaDB client created", path=self._settings.chroma_persist_dir)
        return self._client

    def _get_embedding_fn(self):
        if self._ef is None:
            self._ef = embedding_functions.SentenceTransformerEmbeddingFunction(
                model_name=self._settings.embedding_model
            )
        return self._ef

    def _get_collection(self) -> chromadb.Collection:
        if self._collection is None:
            self._collection = self._get_client().get_or_create_collection(
                name=self._settings.chroma_collection_name,
                embedding_function=self._get_embedding_fn(),
                metadata={"hnsw:space": "cosine"},
            )
            logger.info(
                "ChromaDB collection ready",
                name=self._settings.chroma_collection_name,
            )
        return self._collection

    async def upsert_chunks(self, chunks: List[TextChunk]) -> int:
        """Embed and store chunks. Returns count stored."""
        if not chunks:
            return 0

        loop = asyncio.get_running_loop()

        def _upsert() -> int:
            col = self._get_collection()
            col.upsert(
                ids=[c.chunk_id for c in chunks],
                documents=[c.text for c in chunks],
                metadatas=[
                    {
                        "document_id": c.document_id,
                        "page": c.page or 0,
                        **c.metadata,
                    }
                    for c in chunks
                ],
            )
            return len(chunks)

        count = await loop.run_in_executor(None, _upsert)
        logger.info("Upserted chunks", count=count)
        return count

    async def query(
        self,
        query_text: str,
        year: int,
        semester: int,
        subject: str,
        unit: str,
        top_k: int = 8,
    ) -> List[Dict[str, Any]]:
        """Semantic search with metadata filter."""
        loop = asyncio.get_running_loop()

        def _query() -> List[Dict[str, Any]]:
            col = self._get_collection()
            where_filter = {
                "$and": [
                    {"year": {"$eq": year}},
                    {"semester": {"$eq": semester}},
                    {"subject": {"$eq": subject}},
                    {"unit": {"$eq": unit}},
                ]
            }
            results = col.query(
                query_texts=[query_text],
                n_results=top_k,
                where=where_filter,
                include=["documents", "metadatas", "distances"],
            )
            items = []
            if results and results["ids"]:
                for i, chunk_id in enumerate(results["ids"][0]):
                    items.append(
                        {
                            "chunk_id": chunk_id,
                            "text": results["documents"][0][i],
                            "metadata": results["metadatas"][0][i],
                            "score": 1.0 - results["distances"][0][i],
                        }
                    )
            return items

        return await loop.run_in_executor(None, _query)

    async def delete_by_document(self, document_id: str) -> None:
        """Remove all chunks for a document."""
        loop = asyncio.get_running_loop()

        def _delete() -> None:
            col = self._get_collection()
            col.delete(where={"document_id": {"$eq": document_id}})

        await loop.run_in_executor(None, _delete)
        logger.info("Deleted chunks for document", document_id=document_id)

    async def list_distinct_metadata(
        self,
        field: str,
        filters: Optional[Dict[str, Any]] = None,
    ) -> List[str]:
        """Get distinct values for a metadata field."""
        loop = asyncio.get_running_loop()

        def _list() -> List[str]:
            col = self._get_collection()
            where = {}
            if filters:
                if len(filters) == 1:
                    k, v = next(iter(filters.items()))
                    where = {k: {"$eq": v}}
                else:
                    where = {
                        "$and": [{k: {"$eq": v}} for k, v in filters.items()]
                    }

            kwargs: Dict[str, Any] = {"include": ["metadatas"]}
            if where:
                kwargs["where"] = where

            results = col.get(**kwargs)
            values = set()
            for meta in (results.get("metadatas") or []):
                if field in meta:
                    values.add(str(meta[field]))
            return sorted(values)

        return await loop.run_in_executor(None, _list)


@lru_cache(maxsize=1)
def get_vector_store() -> VectorStoreService:
    return VectorStoreService()