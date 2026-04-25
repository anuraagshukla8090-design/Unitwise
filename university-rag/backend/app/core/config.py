"""
Application configuration using Pydantic Settings.
All values are loaded from environment variables or .env file.
"""

from functools import lru_cache
from typing import List
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    # ── Backblaze B2 ─────────────────────────────────────────────────
    b2_application_key_id: str = Field(..., alias="B2_APPLICATION_KEY_ID")
    b2_application_key: str = Field(..., alias="B2_APPLICATION_KEY")
    b2_bucket_name: str = Field(..., alias="B2_BUCKET_NAME")
    b2_bucket_id: str = Field(..., alias="B2_BUCKET_ID")

   
    openrouter_api_key: str = Field(..., alias="OPENROUTER_API_KEY")

    # ── ChromaDB ─────────────────────────────────────────────────────
    chroma_persist_dir: str = Field(
        default="./chroma_db", alias="CHROMA_PERSIST_DIR"
    )
    chroma_collection_name: str = Field(
        default="university_docs", alias="CHROMA_COLLECTION_NAME"
    )

    # ── App ──────────────────────────────────────────────────────────
    app_secret_key: str = Field(
        default="change_me_in_production", alias="APP_SECRET_KEY"
    )
    admin_api_key: str = Field(..., alias="ADMIN_API_KEY")
    cors_origins: List[str] = Field(
        default=["http://localhost:5173"], alias="CORS_ORIGINS"
    )
    log_level: str = Field(default="INFO", alias="LOG_LEVEL")

    # ── Chunking ─────────────────────────────────────────────────────
    chunk_size: int = Field(default=800, alias="CHUNK_SIZE")
    chunk_overlap: int = Field(default=150, alias="CHUNK_OVERLAP")
    embedding_model: str = Field(
        default="sentence-transformers/all-MiniLM-L6-v2",
        alias="EMBEDDING_MODEL",
    )


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()