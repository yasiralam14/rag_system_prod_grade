from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from bankrag.retrieval.reranker import SimpleReranker
from bankrag.retrieval.vector_store import SearchResult, VectorStore


@dataclass(frozen=True)
class RetrievalRequest:
    query: str
    top_k: int = 6
    filters: dict[str, Any] | None = None
    candidate_k: int = 20


class HybridRetriever:
    """Metadata-aware retrieval wrapper with reranking.

    The backing store can be local in-memory, pgvector, or another implementation
    that follows the VectorStore protocol.
    """

    def __init__(self, vector_store: VectorStore, reranker: SimpleReranker | None = None):
        self.vector_store = vector_store
        self.reranker = reranker or SimpleReranker()

    def retrieve(self, request: RetrievalRequest) -> list[SearchResult]:
        candidates = self.vector_store.search(
            request.query,
            top_k=max(request.top_k, request.candidate_k),
            filters=request.filters,
        )
        reranked = self.reranker.rerank(request.query, candidates)
        return reranked[: request.top_k]

    def retrieve_by_company(
        self,
        query: str,
        *,
        tickers: list[str],
        top_k_per_company: int = 3,
    ) -> list[SearchResult]:
        merged: list[SearchResult] = []
        for ticker in tickers:
            merged.extend(
                self.retrieve(
                    RetrievalRequest(
                        query=query,
                        top_k=top_k_per_company,
                        filters={"ticker": ticker},
                        candidate_k=top_k_per_company * 4,
                    )
                )
            )
        return self.reranker.rerank(query, merged)
