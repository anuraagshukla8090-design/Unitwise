from __future__ import annotations

from fastapi import APIRouter, HTTPException, status

from app.core.logging import get_logger
from app.schemas.schemas import ChatRequest, ChatResponse, SourceChunk
from app.services.llm import get_llm_service
from app.services.vectorstore import get_vector_store

logger = get_logger(__name__)
router = APIRouter(prefix="/chat", tags=["Chat"])


@router.post("/", response_model=ChatResponse)
async def chat(request: ChatRequest) -> ChatResponse:
    """
    RAG pipeline:
    1. Retrieve chunks from ChromaDB
    2. Send context + question to LLM
    3. Return answer + sources
    """

    vectorstore = get_vector_store()
    llm = get_llm_service()

    # STEP 1: Retrieve chunks
    try:
        chunks = await vectorstore.query(
            query_text=request.question,
            year=request.year,
            semester=request.semester,
            subject=request.subject,
            unit=request.unit,
            top_k=request.top_k,
        )
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Vector error: {str(e)}")

    if not chunks:
        raise HTTPException(
            status_code=404,
            detail="No data found. Upload documents first.",
        )

    # STEP 2: LLM call
    try:
        answer = await llm.chat_completion(
            question=request.question,
            context_chunks=chunks,
            history=request.history,
        )
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"LLM ERROR: {str(e)}")

    # STEP 3: Format sources
    sources = []
    for c in chunks:
        sources.append(
            SourceChunk(
                chunk_id=c["chunk_id"],
                text=c["text"][:300],
                document_id=c["metadata"].get("document_id", ""),
                filename=c["metadata"].get("filename", ""),
                page=c["metadata"].get("page"),
                score=round(c["score"], 4),
            )
        )

    return ChatResponse(
        answer=answer,
        sources=sources,
        model="openrouter-mistral",
    )