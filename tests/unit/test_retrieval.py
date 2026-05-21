import unittest

from bankrag.retrieval.vector_store import InMemoryVectorStore


class RetrievalTest(unittest.TestCase):
    def test_in_memory_vector_store_searches_with_metadata(self) -> None:
        store = InMemoryVectorStore()
        store.upsert(
            [
                {
                    "chunk_id": "a",
                    "text": "liquidity risk and deposit trends",
                    "company": "A",
                    "ticker": "AAA",
                },
                {
                    "chunk_id": "b",
                    "text": "unrelated card rewards",
                    "company": "B",
                    "ticker": "BBB",
                },
            ]
        )

        results = store.search("deposit liquidity", top_k=1)

        self.assertEqual(results[0].metadata["chunk_id"], "a")
