
import shutil
import tempfile
from pathlib import Path

from fastapi import APIRouter, UploadFile, File, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.services.ingestion_service import ingestion_service
from enum import Enum

class ChunkingStrategy(str, Enum):
    recursive = "recursive"
    paragraph = "paragraph"

router = APIRouter(prefix="/documents", tags=["Documents"])

MAX_FILE_SIZE = 10 * 1024 * 1024
ALLOWED_EXTENSIONS = {".pdf", ".txt"}


@router.post("/upload")
def upload_document(
    file: UploadFile = File(...),
    chunking_strategy: ChunkingStrategy = ChunkingStrategy.recursive,
    db: Session = Depends(get_db),
):
    extension = Path(file.filename or "").suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Only PDF and TXT files are supported.",
        )

    temp_path = None

    try:
        with tempfile.NamedTemporaryFile(
            delete=False,
            suffix=extension,
        ) as temp_file:
            temp_path = Path(temp_file.name)
            size = 0

            while content := file.file.read(1024 * 1024):
                size += len(content)

                if size > MAX_FILE_SIZE:
                    raise HTTPException(
                        status_code=413,
                        detail="File size exceeds 10 MB.",
                    )

                temp_file.write(content)

        if size == 0:
            raise HTTPException(
                status_code=400,
                detail="Uploaded file is empty.",
            )

        document = ingestion_service.ingest_document(
            db=db,
            file_path=str(temp_path),
            chunking_strategy=chunking_strategy.value,
            original_filename=file.filename,
        )

        return {
            "document_id": str(document.id),
            "filename": document.filename,
            "status": document.status,
            "total_chunks": document.total_chunks,
        }

    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    finally:
        if temp_path and temp_path.exists():
            temp_path.unlink()

        file.file.close()
