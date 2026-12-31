
from app.services.embedding_service import embedding_service
from app.repositories.vector_repository import vector_repository


class RetrievalService:
    def retrieve(
        self,
        query: str,
        top_k: int = 5,
        document_id: str | None = None,
    ) -> list[dict]:

        if not query.strip():
            raise ValueError("Search query cannot be empty.")

        if top_k < 1:
            raise ValueError("top_k must be at least 1.")

        query_vector = embedding_service.generate_embedding(query)

        results = vector_repository.search(
            query_vector=query_vector,
            limit=top_k,
            document_id=document_id,
            score_threshold=0.3,
        )

        retrieved_chunks = []

        for point in results:
            retrieved_chunks.append({
                "chunk_id": point.payload.get("chunk_id"),
                "document_id": point.payload.get("document_id"),
                "text": point.payload.get("text"),
                "score": point.score,
            })

        return retrieved_chunks


retrieval_service = RetrievalService()
