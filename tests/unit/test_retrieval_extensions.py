import unittest

from bankrag.retrieval import HybridRetriever, RetrievalRequest, SimpleReranker
from bankrag.retrieval.vector_store import InMemoryVectorStore, SearchResult


class RetrievalExtensionsTest(unittest.TestCase):
    def test_reranker_boosts_domain_sections(self) -> None:
        results = [
            SearchResult("deposit liquidity", 0.5, {"section": "general", "chunk_id": "a"}),
            SearchResult("deposit liquidity", 0.5, {"section": "liquidity", "chunk_id": "b"}),
        ]

        reranked = SimpleReranker().rerank("deposit liquidity", results)

        self.assertEqual(reranked[0].metadata["chunk_id"], "b")

    def test_hybrid_retriever_applies_filters(self) -> None:
        store = InMemoryVectorStore()
        store.upsert(
            [
                {
                    "chunk_id": "jpm",
                    "text": "deposit liquidity",
                    "ticker": "JPM",
                    "section": "liquidity",
                },
                {
                    "chunk_id": "bac",
                    "text": "deposit liquidity",
                    "ticker": "BAC",
                    "section": "liquidity",
                },
            ]
        )

        results = HybridRetriever(store).retrieve(
            RetrievalRequest("deposit", filters={"ticker": "BAC"}, top_k=2)
        )

        self.assertEqual(len(results), 1)
        self.assertEqual(results[0].metadata["ticker"], "BAC")
