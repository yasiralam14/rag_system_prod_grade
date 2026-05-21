from __future__ import annotations

from dataclasses import dataclass

from bankrag.guardrails import validate_citations


@dataclass(frozen=True)
class AnswerQualityCheck:
    expected_term_coverage: float
    citation_passed: bool
    refusal: bool
    hallucination_markers: list[str]


HALLUCINATION_MARKERS = [
    "guaranteed",
    "certainly",
    "without risk",
    "no evidence needed",
    "source unavailable but",
]


def check_answer_quality(
    answer: str,
    *,
    expected_terms: set[str],
    citation_count: int,
) -> AnswerQualityCheck:
    lowered = answer.lower()
    covered = {term for term in expected_terms if term.lower() in lowered}
    markers = [marker for marker in HALLUCINATION_MARKERS if marker in lowered]
    citation_check = validate_citations(answer, [object()] * citation_count)
    return AnswerQualityCheck(
        expected_term_coverage=len(covered) / len(expected_terms) if expected_terms else 1.0,
        citation_passed=bool(citation_check["passed"]) if citation_count else True,
        refusal="do not have enough evidence" in lowered or "could not produce" in lowered,
        hallucination_markers=markers,
    )
