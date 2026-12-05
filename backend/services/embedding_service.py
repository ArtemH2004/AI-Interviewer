"""Text embeddings and retrieval of relevant candidate context."""
import math
from http import HTTPStatus

import httpx
from fastapi import HTTPException

from backend.constants import (
    CONTEXT_CHUNK_SEPARATOR,
    EMBEDDING_COUNT_ERROR,
    EMBEDDING_DIMENSIONS_ERROR,
    INVALID_EMBEDDINGS_ERROR,
    INVALID_EMBEDDING_VECTOR_ERROR,
    OLLAMA_EMBED_ENDPOINT,
    RETRIEVED_CHUNK_COUNT_ERROR,
    VECTOR_LENGTH_ERROR,
)

from backend.config import (
    CONTEXT_CHUNK_SIZE_CHARACTERS, EMBEDDING_MODEL_NAME,
    EMBEDDING_REQUEST_TIMEOUT_SECONDS, RETRIEVED_CONTEXT_CHUNK_COUNT,
)
from backend.managers.ollama_manager import OllamaManager
from .chunk_service import ChunkService


def cosine_similarity(query_vector: list[float], context_vector: list[float]) -> float:
    """Compare a question embedding with a context chunk embedding."""
    if len(query_vector) != len(context_vector):
        raise ValueError(VECTOR_LENGTH_ERROR)

    query_magnitude = math.sqrt(sum(value ** 2 for value in query_vector))
    context_magnitude = math.sqrt(sum(value ** 2 for value in context_vector))
    if query_magnitude == 0 or context_magnitude == 0:
        return 0.0

    dot_product = sum(
        query_value * context_value
        for query_value, context_value in zip(query_vector, context_vector)
    )
    return dot_product / (query_magnitude * context_magnitude)


class EmbeddingService:
    def __init__(self, manager: OllamaManager | None = None):
        self.manager = manager if manager is not None else OllamaManager(
            EMBEDDING_MODEL_NAME, EMBEDDING_REQUEST_TIMEOUT_SECONDS
        )

    async def embed(self, texts: list[str]) -> list[list[float]]:
        if not texts:
            return []
        response = await self.manager.post(OLLAMA_EMBED_ENDPOINT, {"input": texts})
        return self._parse_embeddings(response, len(texts))

    @classmethod
    def _parse_embeddings(cls, response: httpx.Response, expected_count: int) -> list[list[float]]:
        try:
            embeddings = response.json()["embeddings"]
            if not isinstance(embeddings, list) or len(embeddings) != expected_count:
                raise ValueError(EMBEDDING_COUNT_ERROR)
            if not all(cls._is_valid_vector(vector) for vector in embeddings):
                raise ValueError(INVALID_EMBEDDING_VECTOR_ERROR)
            if len({len(vector) for vector in embeddings}) != 1:
                raise ValueError(EMBEDDING_DIMENSIONS_ERROR)
            return embeddings
        except (ValueError, KeyError, TypeError) as exc:
            raise HTTPException(HTTPStatus.BAD_GATEWAY, INVALID_EMBEDDINGS_ERROR) from exc

    @staticmethod
    def _is_valid_vector(vector: object) -> bool:
        return isinstance(vector, list) and bool(vector) and all(
            isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)
            for value in vector
        )

    async def retrieve(self, query: str, context: str, top_k: int = RETRIEVED_CONTEXT_CHUNK_COUNT,
                       chunk_size: int = CONTEXT_CHUNK_SIZE_CHARACTERS) -> list[str]:
        """Return the most similar chunks in their original order."""
        if top_k <= 0:
            raise ValueError(RETRIEVED_CHUNK_COUNT_ERROR)
        chunks = ChunkService(chunk_size).split(context)
        if len(chunks) <= top_k:
            return chunks
        query_vector, *chunk_vectors = await self.embed([query, *chunks])
        scores = [cosine_similarity(query_vector, chunk_vector) for chunk_vector in chunk_vectors]
        best = sorted(range(len(chunks)), key=lambda index: scores[index], reverse=True)[:top_k]
        return [chunks[index] for index in sorted(best)]

    async def select_context(self, query: str, context: str) -> str:
        return CONTEXT_CHUNK_SEPARATOR.join(await self.retrieve(query, context))

    async def health(self) -> str:
        return await self.manager.health()
