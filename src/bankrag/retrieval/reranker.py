from __future__ import annotations

import re
from dataclasses import dataclass

from bankrag.retrieval.vector_store import SearchResult

TOKEN_RE = re.compile(r"[A-Za-z0-9_]+")


@dataclass(frozen=True)
class RerankConfig:
    lexical_weight: float = 0.35
    vector_weight: float = 0.65
    section_boosts: dict[str, float] | None = None


class SimpleReranker:
    def __init__(self, config: RerankConfig | None = None):
        self.config = config or RerankConfig()

    def rerank(self, query: str, results: list[SearchResult]) -> list[SearchResult]:
        query_terms = set(_tokens(query))
        reranked: list[SearchResult] = []
        for result in results:
            lexical = _lexical_overlap(query_terms, result.text)
            section = str(result.metadata.get("section", "general"))
            section_boost = (self.config.section_boosts or DEFAULT_SECTION_BOOSTS).get(section, 0.0)
            score = (
                self.config.vector_weight * result.score
                + self.config.lexical_weight * lexical
                + section_boost
            )
            reranked.append(
                SearchResult(
                    text=result.text,
                    score=score,
                    metadata={**result.metadata, "base_score": result.score},
                )
            )
        return sorted(reranked, key=lambda item: item.score, reverse=True)


DEFAULT_SECTION_BOOSTS = {
    "risk_factors": 0.06,
    "mda": 0.05,
    "liquidity": 0.08,
    "credit_losses": 0.08,
}


def _tokens(text: str) -> list[str]:
    return [token.lower() for token in TOKEN_RE.findall(text)]


def _lexical_overlap(query_terms: set[str], text: str) -> float:
    if not query_terms:
        return 0.0
    text_terms = set(_tokens(text))
    return len(query_terms & text_terms) / len(query_terms)
