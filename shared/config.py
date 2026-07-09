"""
Centralized configuration management for all projects
"""
import os
from functools import lru_cache
from typing import Optional

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""

    # Environment
    environment: str = os.getenv("ENVIRONMENT", "development")
    log_level: str = os.getenv("LOG_LEVEL", "INFO")

    # Database
    database_url: str = os.getenv(
        "DATABASE_URL", "postgresql://aiengineering:password@localhost:5432/aiengineering"
    )
    database_pool_size: int = int(os.getenv("DATABASE_POOL_SIZE", "10"))
    database_max_overflow: int = int(os.getenv("DATABASE_MAX_OVERFLOW", "20"))

    # Vector Database
    vector_db_type: str = os.getenv("VECTOR_DB_TYPE", "pgvector")  # pgvector or qdrant
    vector_db_url: Optional[str] = os.getenv("VECTOR_DB_URL")
    qdrant_url: Optional[str] = os.getenv("QDRANT_URL", "http://localhost:6333")

    # Redis
    redis_url: str = os.getenv("REDIS_URL", "redis://localhost:6379")

    # LLM APIs
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")
    anthropic_api_key: str = os.getenv("ANTHROPIC_API_KEY", "")
    google_api_key: Optional[str] = os.getenv("GOOGLE_API_KEY")
    azure_openai_key: Optional[str] = os.getenv("AZURE_OPENAI_KEY")
    azure_openai_endpoint: Optional[str] = os.getenv("AZURE_OPENAI_ENDPOINT")

    # LLM Models
    default_gpt_model: str = os.getenv("DEFAULT_GPT_MODEL", "gpt-4-turbo")
    default_claude_model: str = os.getenv("DEFAULT_CLAUDE_MODEL", "claude-3-opus-20240229")

    # Embeddings
    embedding_model: str = os.getenv("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")
    embedding_batch_size: int = int(os.getenv("EMBEDDING_BATCH_SIZE", "32"))

    # RAG
    chunk_size: int = int(os.getenv("CHUNK_SIZE", "1024"))
    chunk_overlap: int = int(os.getenv("CHUNK_OVERLAP", "200"))
    retrieval_top_k: int = int(os.getenv("RETRIEVAL_TOP_K", "5"))

    # Authentication
    jwt_secret_key: str = os.getenv("JWT_SECRET_KEY", "dev-secret-key-change-in-production")
    jwt_algorithm: str = "HS256"
    jwt_expiration_hours: int = int(os.getenv("JWT_EXPIRATION_HOURS", "24"))

    # CORS
    cors_origins: list[str] = os.getenv("CORS_ORIGINS", "http://localhost:3000").split(",")

    # API
    api_title: str = "AI Engineering Platform"
    api_version: str = "1.0.0"
    api_prefix: str = "/api/v1"

    # GitHub (for PR Reviewer)
    github_token: Optional[str] = os.getenv("GITHUB_TOKEN")
    github_app_id: Optional[str] = os.getenv("GITHUB_APP_ID")
    github_app_private_key: Optional[str] = os.getenv("GITHUB_APP_PRIVATE_KEY")

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance"""
    return Settings()


# Export settings instance
settings = get_settings()
