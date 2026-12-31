
from uuid import UUID

from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    conversation_id: str = Field(
        min_length=1,
        max_length=100,
    )
    message: str = Field(
        min_length=1,
        max_length=5000,
    )
    top_k: int = Field(default=5, ge=1, le=20)
    document_id: UUID | None = None


class ChatSource(BaseModel):
    chunk_id: str | None = None
    document_id: str | None = None
    text: str
    score: float


class ChatResponse(BaseModel):
    conversation_id: str
    question: str
    search_query: str
    status: str
    answer: str
    sources: list[ChatSource]
