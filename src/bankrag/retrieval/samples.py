from __future__ import annotations

from bankrag.retrieval.vector_store import InMemoryVectorStore


def build_sample_filing_store() -> InMemoryVectorStore:
    store = InMemoryVectorStore()
    store.upsert(sample_filing_chunks())
    return store


def sample_filing_chunks() -> list[dict[str, str]]:
    return [
        {
            "chunk_id": "JPM:demo:0",
            "text": (
                "JPMorgan deposit trends remained sensitive to rate competition, while "
                "liquidity resources exceeded internal stress requirements. Credit loss "
                "provisions reflected card portfolio growth and macroeconomic assumptions."
            ),
            "company": "JPMorgan Chase & Co.",
            "ticker": "JPM",
            "filing_date": "demo",
            "form": "10-Q",
            "section": "liquidity",
            "source_url": "https://www.sec.gov/",
            "accession": "demo",
        },
        {
            "chunk_id": "BAC:demo:0",
            "text": (
                "Bank of America discussed deposit mix pressure, liquidity buffers, and "
                "provision expense connected to commercial real estate and consumer "
                "credit assumptions."
            ),
            "company": "Bank of America Corporation",
            "ticker": "BAC",
            "filing_date": "demo",
            "form": "10-Q",
            "section": "credit_losses",
            "source_url": "https://www.sec.gov/",
            "accession": "demo",
        },
    ]
