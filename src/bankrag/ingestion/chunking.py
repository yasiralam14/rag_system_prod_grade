from __future__ import annotations

import re
from dataclasses import dataclass

SECTION_PATTERNS = {
    "risk_factors": re.compile(r"item\s+1a\.?\s+risk\s+factors", re.IGNORECASE),
    "mda": re.compile(r"item\s+7\.?\s+management'?s\s+discussion", re.IGNORECASE),
    "liquidity": re.compile(r"liquidity\s+and\s+capital\s+resources", re.IGNORECASE),
    "credit_losses": re.compile(
        r"credit\s+loss(?:es)?|allowance\s+for\s+credit\s+losses",
        re.IGNORECASE,
    ),
}


@dataclass(frozen=True)
class FilingChunk:
    chunk_id: str
    text: str
    company: str
    ticker: str
    filing_date: str
    form: str
    section: str
    source_url: str
    accession: str


def normalize_text(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def detect_section(text: str) -> str:
    for section, pattern in SECTION_PATTERNS.items():
        if pattern.search(text):
            return section
    return "general"


def chunk_filing_text(
    text: str,
    *,
    company: str,
    ticker: str,
    filing_date: str,
    form: str,
    source_url: str,
    accession: str,
    max_chars: int = 1800,
    overlap: int = 250,
) -> list[FilingChunk]:
    clean = normalize_text(text)
    if not clean:
        return []
    chunks: list[FilingChunk] = []
    start = 0
    idx = 0
    while start < len(clean):
        end = min(start + max_chars, len(clean))
        window = clean[start:end]
        section = detect_section(window)
        chunks.append(
            FilingChunk(
                chunk_id=f"{ticker}:{accession}:{idx}",
                text=window,
                company=company,
                ticker=ticker,
                filing_date=filing_date,
                form=form,
                section=section,
                source_url=source_url,
                accession=accession,
            )
        )
        if end == len(clean):
            break
        start = max(0, end - overlap)
        idx += 1
    return chunks
