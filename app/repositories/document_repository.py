
import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import Document


class DocumentRepository:

    def create(self, db: Session, document: Document) -> Document:
        db.add(document)
        db.flush()
        return document

    def get_by_id(
        self, db: Session, document_id: uuid.UUID
    ) -> Document | None:
        statement = select(Document).where(Document.id == document_id)
        return db.scalars(statement).first()

    def get_by_hash(
        self, db: Session, file_hash: str
    ) -> Document | None:
        statement = select(Document).where(Document.file_hash == file_hash)
        return db.scalars(statement).first()

    def update_status(
        self, db: Session, document_id: uuid.UUID, status: str
    ) -> Document | None:
        document = self.get_by_id(db, document_id)

        if document is None:
            return None

        document.status = status
        db.flush()
        return document


document_repository = DocumentRepository()
