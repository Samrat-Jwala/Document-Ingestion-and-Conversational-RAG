from app.services.document_processing_service import (
    document_processing_service as processor
)

text = "\n\n".join(
    [
        f"Paragraph {i}: " + (
            "Artificial intelligence and retrieval augmented generation "
            "are important technologies for building intelligent systems. "
        ) * 15
        for i in range(1, 8)
    ]
)

recursive = processor.recursive_chunking(text)
paragraph = processor.paragraph_chunking(text)

print("Original characters:", len(text))

print("\nRECURSIVE")
for i, chunk in enumerate(recursive):
    print(f"Chunk {i}: {len(chunk)} characters")

print("\nPARAGRAPH")
for i, chunk in enumerate(paragraph):
    print(f"Chunk {i}: {len(chunk)} characters")