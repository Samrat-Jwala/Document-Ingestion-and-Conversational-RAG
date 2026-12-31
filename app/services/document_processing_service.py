
import re
from pathlib import Path

import pymupdf
from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.core.config import settings


class DocumentProcessingService:

    def extract_text(self, file_path: str) -> str:
        path = Path(file_path)
        extension = path.suffix.lower()

        if extension == ".pdf":
            text_parts = []

            with pymupdf.open(file_path) as document:
                for page in document:
                    text_parts.append(page.get_text())

            text = "\n".join(text_parts)

        elif extension == ".txt":
            text = path.read_text(encoding="utf-8")

        else:
            raise ValueError("Unsupported file format")

        return self.clean_text(text)

    def clean_text(self, text: str) -> str:
        text = text.replace("\x00", "")
        text = re.sub(r"[ \t]+", " ", text)
        text = re.sub(r"\n{3,}", "\n\n", text)
        return text.strip()

    def recursive_chunking(self, text: str) -> list[str]:
        splitter = RecursiveCharacterTextSplitter(
            chunk_size=settings.CHUNK_SIZE,
            chunk_overlap=settings.CHUNK_OVERLAP,
            separators=["\n\n", "\n", ". ", " ", ""],
        )

        return splitter.split_text(text)

    
    def paragraph_chunking(self, text: str) -> list[str]:
        paragraphs = [
            paragraph.strip()
            for paragraph in text.split("\n\n")
            if paragraph.strip()
        ]

        chunks = []
        current_chunk = ""

        fallback_splitter = RecursiveCharacterTextSplitter(
            chunk_size=settings.CHUNK_SIZE,
            chunk_overlap=settings.CHUNK_OVERLAP,
            separators=["\n", ". ", " ", ""],
        )

        for paragraph in paragraphs:

            if len(paragraph) > settings.CHUNK_SIZE:
                if current_chunk:
                    chunks.append(current_chunk)
                    current_chunk = ""

                chunks.extend(fallback_splitter.split_text(paragraph))
                continue

            candidate = (
                f"{current_chunk}\n\n{paragraph}"
                if current_chunk else paragraph
            )

            if len(candidate) <= settings.CHUNK_SIZE:
                current_chunk = candidate
            else:
                if current_chunk:
                    chunks.append(current_chunk)

                current_chunk = paragraph

        if current_chunk:
            chunks.append(current_chunk)

        return chunks


document_processing_service = DocumentProcessingService()
