from app.services.document_processing_service import (
    document_processing_service as processor
)

text = """
Artificial intelligence is transforming technology.

Machine learning is a subset of artificial intelligence.
"""

chunks = processor.create_processed_chunks(text, "recursive")

for chunk in chunks:
    print(chunk.model_dump())