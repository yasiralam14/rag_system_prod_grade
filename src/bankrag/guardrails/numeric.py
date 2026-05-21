from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any

NUMBER_RE = re.compile(r"(?<![A-Za-z])[-+]?\d[\d,]*(?:\.\d+)?%?")


@dataclass(frozen=True)
class NumericClaimCheck:
    claim_count: int
    matched_count: int
    unmatched_numbers: list[str]
    passed: bool


class NumericClaimValidator:
    def validate(self, answer: str, evidence_rows: list[dict[str, Any]]) -> NumericClaimCheck:
        answer_numbers = NUMBER_RE.findall(answer)
        if not answer_numbers:
            return NumericClaimCheck(
                claim_count=0,
                matched_count=0,
                unmatched_numbers=[],
                passed=True,
            )
        evidence_values = self._flatten_numeric_values(evidence_rows)
        unmatched = []
        for raw_number in answer_numbers:
            parsed = self._parse_number(raw_number)
            if parsed is None:
                continue
            if not self._has_close_match(parsed, evidence_values):
                unmatched.append(raw_number)
        return NumericClaimCheck(
            claim_count=len(answer_numbers),
            matched_count=len(answer_numbers) - len(unmatched),
            unmatched_numbers=unmatched,
            passed=not unmatched,
        )

    @staticmethod
    def _flatten_numeric_values(rows: list[dict[str, Any]]) -> list[float]:
        values: list[float] = []
        for row in rows:
            for value in row.values():
                if isinstance(value, int | float):
                    values.append(float(value))
                elif isinstance(value, str):
                    parsed = NumericClaimValidator._parse_number(value)
                    if parsed is not None:
                        values.append(parsed)
        return values

    @staticmethod
    def _parse_number(value: str) -> float | None:
        cleaned = value.replace(",", "").strip()
        is_percent = cleaned.endswith("%")
        cleaned = cleaned.rstrip("%")
        try:
            parsed = float(cleaned)
        except ValueError:
            return None
        return parsed / 100 if is_percent else parsed

    @staticmethod
    def _has_close_match(value: float, evidence_values: list[float]) -> bool:
        for evidence in evidence_values:
            tolerance = max(0.01, abs(evidence) * 0.005)
            if abs(value - evidence) <= tolerance:
                return True
        return False
