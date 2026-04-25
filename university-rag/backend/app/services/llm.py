from __future__ import annotations
from functools import lru_cache
from typing import List

import httpx
from app.core.config import get_settings
from app.schemas.schemas import ChatMessage


SYSTEM_PROMPT = """You are a smart university assistant.

Use the provided context to answer the question clearly.

Rules:
- If context is useful → use it
- If context is weak → still answer using your knowledge
- Always explain in simple student-friendly language
- Give structured answers (headings + bullet points)
- Keep answers clear and useful

Do NOT say "not in context" unless absolutely necessary.
"""


class LLMService:
    def __init__(self):
        self.settings = get_settings()
        self.client = httpx.AsyncClient(
            base_url="https://openrouter.ai/api/v1",
            headers={
                "Authorization": f"Bearer {self.settings.openrouter_api_key}",
                "Content-Type": "application/json",
                "HTTP-Referer": "http://localhost:5173",
                "X-Title": "UniRAG",
            },
            timeout=60.0,
        )

    async def chat_completion(
        self,
        question: str,
        context_chunks: List[dict],
        history: List[ChatMessage] | None = None,
    ) -> str:

        context = "\n\n".join([
    f"[Source {i+1}]\n{c['text'][:500]}"
    for i, c in enumerate(context_chunks)
])
        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {
                "role": "user",
                "content": f"Context:\n{context}\n\nQuestion:\n{question}",
            },
        ]

        try:
            response = await self.client.post(
                "/chat/completions",
                json={
                    "model":"meta-llama/llama-3-8b-instruct",
                    "messages": messages,
                },
            )

            print("STATUS:", response.status_code)
            print("RAW RESPONSE:", response.text)

            if response.status_code != 200:
                return f"LLM API Error: {response.text}"

            data = response.json()

            return data.get("choices", [{}])[0].get("message", {}).get(
                "content", "No response from LLM"
            )

        except Exception as e:
            print("LLM EXCEPTION:", str(e))
            return "LLM crashed internally"

    async def aclose(self):
        await self.client.aclose()


@lru_cache
def get_llm_service():
    return LLMService()