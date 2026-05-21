from __future__ import annotations

import urllib.request
from dataclasses import asdict, dataclass

from bankrag.data import BANK_COMPANIES
from bankrag.ingestion.chunking import FilingChunk, chunk_filing_text
from bankrag.retrieval.vector_store import VectorStore
from bankrag.sec.client import SecClient


@dataclass(frozen=True)
class IngestionResult:
    filings_seen: int
    chunks_indexed: int
    tickers: list[str]


class IngestionPipeline:
    def __init__(self, sec_client: SecClient, vector_store: VectorStore):
        self.sec_client = sec_client
        self.vector_store = vector_store

    def ingest_recent_filings(
        self,
        tickers: list[str],
        filings_per_company: int = 2,
    ) -> IngestionResult:
        all_chunks: list[FilingChunk] = []
        filings_seen = 0
        for ticker in tickers:
            company = BANK_COMPANIES[ticker]
            filings = self.sec_client.recent_filings(company["cik"], limit=filings_per_company)
            filings_seen += len(filings)
            for filing in filings:
                text = self._download_document(filing["document_url"])
                all_chunks.extend(
                    chunk_filing_text(
                        text,
                        company=company["name"],
                        ticker=ticker,
                        filing_date=filing["filing_date"],
                        form=filing["form"],
                        source_url=filing["document_url"],
                        accession=filing["accession"],
                    )
                )
        self.vector_store.upsert([asdict(chunk) for chunk in all_chunks])
        return IngestionResult(
            filings_seen=filings_seen,
            chunks_indexed=len(all_chunks),
            tickers=tickers,
        )

    @staticmethod
    def _download_document(url: str) -> str:
        request = urllib.request.Request(
            url,
            headers={"User-Agent": "BankingRAGPortfolio/0.1 research@example.com"},
        )
        with urllib.request.urlopen(request, timeout=45) as response:
            return response.read().decode("utf-8", errors="replace")
