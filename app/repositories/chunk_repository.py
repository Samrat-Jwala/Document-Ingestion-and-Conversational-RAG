
import uuid

from sqlalchemy import select, delete
from sqlalchemy.orm import Session

from app.db.models import DocumentChunk


class ChunkRepository:

    def create_many(
        self,
        db: Session,
        chunks: list[DocumentChunk],
    ) -> list[DocumentChunk]:
        db.add_all(chunks)
        db.flush()
        return chunks

    def get_by_id(
        self,
        db: Session,
        chunk_id: uuid.UUID,
    ) -> DocumentChunk | None:
        statement = select(DocumentChunk).where(
            DocumentChunk.id == chunk_id
        )
        return db.scalars(statement).first()

    def get_by_document_id(
        self,
        db: Session,
        document_id: uuid.UUID,
    ) -> list[DocumentChunk]:
        statement = (
            select(DocumentChunk)
            .where(DocumentChunk.document_id == document_id)
            .order_by(DocumentChunk.chunk_index)
        )
        return list(db.scalars(statement).all())

    def delete_by_document_id(
        self,
        db: Session,
        document_id: uuid.UUID,
    ) -> None:
        statement = delete(DocumentChunk).where(
            DocumentChunk.document_id == document_id
        )
        db.execute(statement)
        db.flush()


chunk_repository = ChunkRepository()
