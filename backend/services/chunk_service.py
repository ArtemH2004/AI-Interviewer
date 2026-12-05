"""Split candidate context into bounded chunks."""
import re

from backend.constants import (
    CHUNK_SIZE_ERROR,
    SENTENCE_SPLIT_PATTERN,
)

from backend.config import CONTEXT_CHUNK_SIZE_CHARACTERS


class ChunkService:
    def __init__(self, chunk_size: int = CONTEXT_CHUNK_SIZE_CHARACTERS):
        if chunk_size <= 0:
            raise ValueError(CHUNK_SIZE_ERROR)
        self.chunk_size = chunk_size

    def split(self, text: str) -> list[str]:
        sentences = [part.strip() for part in re.split(SENTENCE_SPLIT_PATTERN, text) if part.strip()]
        parts = []
        for sentence in sentences:
            parts.extend(self._split_sentence(sentence))
        return self._pack(parts)

    def _split_sentence(self, sentence: str) -> list[str]:
        if len(sentence) <= self.chunk_size:
            return [sentence]
        parts = []
        for word in sentence.split():
            parts.extend(word[index:index + self.chunk_size] for index in range(0, len(word), self.chunk_size))
        return self._pack(parts)

    def _pack(self, parts: list[str]) -> list[str]:
        chunks = []
        current = ""
        for part in parts:
            if current and len(current) + 1 + len(part) > self.chunk_size:
                chunks.append(current)
                current = ""
            current = f"{current} {part}" if current else part
        if current:
            chunks.append(current)
        return chunks
