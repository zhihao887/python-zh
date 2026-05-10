"""Embedding service with remote-first and local fallback behavior."""
import numpy as np
from langchain_openai import OpenAIEmbeddings
from sklearn.feature_extraction.text import HashingVectorizer

from app.config import (
    DEEPSEEK_API_KEY,
    DEEPSEEK_BASE_URL,
    EMBEDDING_API_KEY,
    EMBEDDING_BASE_URL,
    EMBEDDING_DIM,
    EMBEDDING_LOCAL_FALLBACK,
    EMBEDDING_MODEL,
)
from app.utils.text import tokenize_text


class EmbeddingService:
    """Provide embeddings via remote API when available, otherwise deterministic local vectors."""

    def __init__(self):
        self.local_dimension = EMBEDDING_DIM
        self.local_vectorizer = HashingVectorizer(
            n_features=self.local_dimension,
            alternate_sign=False,
            norm=None,
            token_pattern=None,
            tokenizer=tokenize_text,
        )
        self.allow_local_fallback = EMBEDDING_LOCAL_FALLBACK
        self.remote_error: str | None = None
        self.backend = "local"

        remote_api_key = EMBEDDING_API_KEY or DEEPSEEK_API_KEY
        remote_base_url = EMBEDDING_BASE_URL or DEEPSEEK_BASE_URL
        self.remote_embeddings = None
        self.remote_enabled = bool(remote_api_key and remote_base_url and EMBEDDING_MODEL)

        if self.remote_enabled:
            self.remote_embeddings = OpenAIEmbeddings(
                api_key=remote_api_key,
                base_url=remote_base_url,
                model=EMBEDDING_MODEL,
            )

    def _local_embed(self, text: str) -> list[float]:
        """Generate a deterministic local embedding vector."""
        matrix = self.local_vectorizer.transform([text])
        vector = matrix.toarray()[0].astype(np.float32)
        norm = np.linalg.norm(vector)
        if norm:
            vector /= norm
        return vector.tolist()

    async def aembed_query(self, text: str) -> list[float]:
        """Embed query text using the configured backend."""
        if self.remote_enabled and self.remote_embeddings is not None:
            try:
                vector = await self.remote_embeddings.aembed_query(text)
                self.backend = "remote"
                return vector
            except Exception as exc:
                self.remote_error = f"{type(exc).__name__}: {exc}"
                self.remote_enabled = False

        if not self.allow_local_fallback:
            raise RuntimeError(f"Remote embedding unavailable: {self.remote_error}")

        self.backend = "local"
        return self._local_embed(text)
