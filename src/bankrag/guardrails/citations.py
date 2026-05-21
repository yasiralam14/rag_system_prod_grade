from __future__ import annotations

import re
from typing import Any

CITATION_RE = re.compile(r"\[(\d+)\]")


def validate_citations(answer: str, citations: list[Any]) -> dict[str, object]:
    if not answer.strip():
        return {"passed": False, "reason": "empty_answer", "citation_count": len(citations)}
    cited_numbers = {int(match) for match in CITATION_RE.findall(answer)}
    if not citations:
        return {"passed": False, "reason": "no_citations_available", "citation_count": 0}
    if not cited_numbers:
        return {
            "passed": False,
            "reason": "answer_missing_bracket_citations",
            "citation_count": len(citations),
        }
    invalid = [number for number in cited_numbers if number < 1 or number > len(citations)]
    return {
        "passed": not invalid,
        "reason": "ok" if not invalid else "citation_index_out_of_range",
        "citation_count": len(citations),
        "used_citations": sorted(cited_numbers),
        "invalid_citations": invalid,
    }
