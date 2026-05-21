import unittest

from bankrag.ingestion import chunk_filing_text


class ChunkingTest(unittest.TestCase):
    def test_chunk_filing_text_preserves_metadata_and_detects_section(self) -> None:
        chunks = chunk_filing_text(
            "Item 1A Risk Factors. Liquidity and capital resources remain important.",
            company="JPMorgan Chase & Co.",
            ticker="JPM",
            filing_date="2025-01-01",
            form="10-Q",
            source_url="https://example.com/filing",
            accession="0000",
            max_chars=80,
        )

        self.assertTrue(chunks)
        self.assertEqual(chunks[0].ticker, "JPM")
        self.assertEqual(chunks[0].section, "risk_factors")
        self.assertEqual(chunks[0].source_url, "https://example.com/filing")
