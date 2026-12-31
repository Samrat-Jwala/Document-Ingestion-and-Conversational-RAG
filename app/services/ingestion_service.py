
import uuid
import hashlib
from pathlib import Path

from sqlalchemy.orm import Session

from app.db.models import Document, DocumentChunk
from app.repositories.document_repository import document_repository
from app.repositories.chunk_repository import chunk_repository
from app.repositories.vector_repository import vector_repository
from app.services.document_processing_service import document_processing_service
from app.services.embedding_service import embedding_service


class IngestionService:

    def ingest_document(
        self,
        db: Session,
        file_path: str,
        chunking_strategy: str = "recursive",
        original_filename: str | None = None,
    ) -> Document:

        path = Path(file_path)

        try:
            # 1. Extract document text
            text = document_processing_service.extract_text(file_path)

            if not text.strip():
                raise ValueError("Document contains no extractable text.")

            # 2. Generate file hash
            file_hash = hashlib.sha256(path.read_bytes()).hexdigest()

            existing = document_repository.get_by_hash(db, file_hash)

            if existing:
                raise ValueError("Document has already been uploaded.")

            # 3. Create document record
            document = Document(
                filename=original_filename or path.name,
                file_type=path.suffix.lower().lstrip("."),
                file_size=path.stat().st_size,
                file_hash=file_hash,
                status="processing",
                chunking_strategy=chunking_strategy,
                total_chunks=0,
            )

            document_repository.create(db, document)
            db.flush()

            # 4. Process document into chunks
            processed_chunks = (
                document_processing_service.create_processed_chunks(
                    text, chunking_strategy
                )
            )

            if not processed_chunks:
                raise ValueError("No chunks were generated.")

            # 5. Generate embeddings
            texts = [chunk.chunk_text for chunk in processed_chunks]
            vectors = embedding_service.generate_embeddings(texts)

            # 6. Save chunks in PostgreSQL
            chunk_records = []

            for chunk in processed_chunks:
                chunk_id = uuid.uuid4()

                chunk_records.append(
                    DocumentChunk(
                        id=chunk_id,
                        document_id=document.id,
                        chunk_index=chunk.chunk_index,
                        chunk_text=chunk.chunk_text,
                        vector_id=chunk_id,
                        token_count=chunk.token_count,
                        chunk_metadata=chunk.metadata,
                    )
                )

            chunk_repository.create_many(db, chunk_records)

            # 7. Store vectors in Qdrant
            vector_repository.create_collection(
                embedding_service.get_embedding_dimension()
            )

            vector_repository.upsert_vectors(
                vectors=vectors,
                chunk_ids=[chunk.id for chunk in chunk_records],
                document_ids=[document.id] * len(chunk_records),
                texts=texts,
            )

            # 8. Update document status
            document.total_chunks = len(chunk_records)
            document.status = "completed"

            db.commit()
            db.refresh(document)

            return document

        except Exception:
            db.rollback()
            raise


ingestion_service = IngestionService()
