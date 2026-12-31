
from sentence_transformers import SentenceTransformer

from app.core.config import settings


class EmbeddingService:

    def __init__(self):
        self.model = SentenceTransformer(settings.EMBEDDING_MODEL)
        self.vector_size = self.model.get_embedding_dimension()

    # returns vector dimensions
    def get_embedding_dimension(self) -> int:
        return self.vector_size

    #validates input text and converts and normalizes embeddings and reurns list of vectors
    def generate_embedding(self, text: str) -> list[float]:
        self.validate_texts([text])
        embedding = self.model.encode(
            text,
            convert_to_numpy=True,
            normalize_embeddings=True,
        )
        return embedding.tolist()

    # process embeddings in a batch of 32 reurns a list of vectors
    def generate_embeddings(self, texts: list[str]) -> list[list[float]]:
        self.validate_texts(texts)
        embeddings = self.model.encode(
            texts,
            convert_to_numpy=True,
            normalize_embeddings=True,
            batch_size=32,
            show_progress_bar=False,
        )
        return embeddings.tolist()

    # counts number of tokens in the text using the embedding model's tokenizer
    def count_tokens(self, text: str) -> int:
        tokens = self.model.tokenizer(
            text,
            add_special_tokens=True,
            truncation=False,
        )
        return len(tokens["input_ids"])

    # checks whether each text exceeds the model's max token limit
    def validate_texts(self, texts: list[str]) -> None:
        for index, text in enumerate(texts):
            token_count = self.count_tokens(text)

            if token_count > self.model.max_seq_length:
                raise ValueError(
                    f"Chunk {index} contains {token_count} tokens. "
                    f"Maximum allowed: {self.model.max_seq_length}."
                )



embedding_service = EmbeddingService()
