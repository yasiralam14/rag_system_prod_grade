from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Protocol

from bankrag.retrieval.embeddings import HashingEmbedder, cosine_similarity


@dataclass(frozen=True)
class SearchResult:
    text: str
    score: float
    metadata: dict[str, Any]


class VectorStore(Protocol):
    def upsert(self, chunks: list[dict[str, Any]]) -> None: ...

    def search(
        self, query: str, *, top_k: int = 6, filters: dict[str, Any] | None = None
    ) -> list[SearchResult]: ...


class InMemoryVectorStore:
    def __init__(self, embedder: HashingEmbedder | None = None):
        self.embedder = embedder or HashingEmbedder()
        self._records: list[dict[str, Any]] = []

    def upsert(self, chunks: list[dict[str, Any]]) -> None:
        for chunk in chunks:
            text = chunk["text"]
            metadata = {key: value for key, value in chunk.items() if key != "text"}
            self._records.append(
                {
                    "text": text,
                    "metadata": metadata,
                    "embedding": self.embedder.embed(text),
                }
            )

    def search(
        self, query: str, *, top_k: int = 6, filters: dict[str, Any] | None = None
    ) -> list[SearchResult]:
        query_embedding = self.embedder.embed(query)
        scored: list[SearchResult] = []
        for record in self._records:
            metadata = record["metadata"]
            if filters and any(metadata.get(key) != value for key, value in filters.items()):
                continue
            scored.append(
                SearchResult(
                    text=record["text"],
                    score=cosine_similarity(query_embedding, record["embedding"]),
                    metadata=metadata,
                )
            )
        return sorted(scored, key=lambda result: result.score, reverse=True)[:top_k]
