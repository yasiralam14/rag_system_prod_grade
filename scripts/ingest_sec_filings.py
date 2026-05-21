from __future__ import annotations

import argparse

from bankrag.config import get_settings
from bankrag.ingestion import IngestionPipeline
from bankrag.retrieval.vector_store import InMemoryVectorStore
from bankrag.sec import SecClient


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--tickers", nargs="+", default=["JPM", "BAC", "WFC", "C", "GS"])
    parser.add_argument("--filings-per-company", type=int, default=2)
    args = parser.parse_args()

    settings = get_settings()
    pipeline = IngestionPipeline(
        sec_client=SecClient(user_agent=settings.sec_user_agent),
        vector_store=InMemoryVectorStore(),
    )
    result = pipeline.ingest_recent_filings(args.tickers, args.filings_per_company)
    print(result)


if __name__ == "__main__":
    main()
