
import uuid

from qdrant_client import QdrantClient, models

from app.core.config import settings


class VectorRepository:

    #Connects to Qdrant using the configured URL and collection name is document_chunks.
    def __init__(self):
        self.client = QdrantClient(url=settings.QDRANT_URL)
        self.collection_name = "document_chunks"

    #Creates a Qdrant collection if it doesn't already exist.
    def create_collection(self, vector_size: int) -> None:
        if not self.client.collection_exists(self.collection_name):
            self.client.create_collection(
                collection_name=self.collection_name,
                vectors_config=models.VectorParams(
                    size=vector_size,
                    distance=models.Distance.COSINE,
                ),
            )

    # Stores document chunk embeddings in Qdrant and saves each chunk's id, docu id, and text as payload
    def upsert_vectors(
        self,
        vectors: list[list[float]],
        chunk_ids: list[uuid.UUID],
        document_ids: list[uuid.UUID],
        texts: list[str],
    ) -> None:
        points = [
            models.PointStruct(
                id=str(chunk_id),
                vector=vector,
                payload={
                    "chunk_id": str(chunk_id),
                    "document_id": str(document_id),
                    "text": text,
                },
            )
            for vector, chunk_id, document_id, text
            in zip(vectors, chunk_ids, document_ids, texts, strict=True)
        ]

        self.client.upsert(
            collection_name=self.collection_name,
            points=points,
        )

    # Searches for the most similar document chunks using a query vector
    def search(
    self,
    query_vector: list[float],
    limit: int = 5,
    document_id: str | None = None,
    score_threshold: float | None = None,
    ):
        query_filter = None

        if document_id:
            query_filter = models.Filter(
                must=[
                    models.FieldCondition(
                        key="document_id",
                        match=models.MatchValue(value=document_id),
                    )
                ]
            )

        results = self.client.query_points(
        collection_name=self.collection_name,
        query=query_vector,
        query_filter=query_filter,
        limit=limit,
        with_payload=True,
        score_threshold=score_threshold,
        )

        return results.points

    # Deletes all stored chunks belonging to specific document
    def delete_by_document_id(self, document_id: uuid.UUID) -> None:
        self.client.delete(
            collection_name=self.collection_name,
            points_selector=models.FilterSelector(
                filter=models.Filter(
                    must=[
                        models.FieldCondition(
                            key="document_id",
                            match=models.MatchValue(
                                value=str(document_id)
                            ),
                        )
                    ]
                )
            ),
        )


vector_repository = VectorRepository()
