
from app.db.database import SessionLocal
from app.services.ingestion_service import ingestion_service

db = SessionLocal()

try:
    document = ingestion_service.ingest_document(
        db=db,
        file_path="experiments/sample.txt",
        chunking_strategy="recursive",
    )

    print("\nINGESTION SUCCESSFUL")
    print("Document ID:", document.id)
    print("Filename:", document.filename)
    print("Status:", document.status)
    print("Total chunks:", document.total_chunks)

except Exception as e:
    print("\nINGESTION FAILED")
    print(type(e).__name__, str(e))

finally:
    db.close()
