
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    APP_NAME: str = "Document Ingestion and Conversational RAG"
    DEBUG: bool = False

    DATABASE_URL: str
    REDIS_URL: str
    QDRANT_URL: str

    EMBEDDING_MODEL: str = "sentence-transformers/all-MiniLM-L6-v2"

    CHUNK_SIZE: int = 500
    CHUNK_OVERLAP: int = 50

    GROQ_API_KEY: str
    GROQ_MODEL: str = "openai/gpt-oss-120b"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()
