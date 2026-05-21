from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class EvidenceDecision:
    supported: bool
    confidence: float
    reason: str


def assess_evidence(
    *,
    retrieval_results: list[Any] | None = None,
    sql_rows: list[dict[str, Any]] | None = None,
    required_citations: bool = True,
) -> EvidenceDecision:
    retrieval_results = retrieval_results or []
    sql_rows = sql_rows or []
    if required_citations and not retrieval_results:
        return EvidenceDecision(False, 0.15, "missing_filing_citations")
    if retrieval_results and sql_rows:
        return EvidenceDecision(True, 0.85, "filing_and_structured_evidence_available")
    if retrieval_results:
        avg_score = sum(getattr(item, "score", 0.0) for item in retrieval_results) / len(
            retrieval_results
        )
        return EvidenceDecision(
            True,
            min(0.75, max(0.35, avg_score + 0.45)),
            "filing_evidence_available",
        )
    if sql_rows:
        return EvidenceDecision(True, 0.65, "structured_evidence_available")
    return EvidenceDecision(False, 0.1, "no_supporting_evidence")
