from typing import Any
from pydantic import BaseModel


class ProcessedChunk(BaseModel):
    chunk_index: int
    chunk_text: str
    token_count: int
    metadata: dict[str, Any] = {}