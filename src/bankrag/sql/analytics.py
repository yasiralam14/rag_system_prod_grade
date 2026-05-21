from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class MetricNarrative:
    title: str
    summary: str
    bullets: list[str]


class BankingMetricNarrator:
    def summarize(self, rows: list[dict[str, Any]], *, metric_name: str) -> MetricNarrative:
        if not rows:
            return MetricNarrative(
                title=metric_name,
                summary="No structured banking metrics were available.",
                bullets=[],
            )
        numeric_columns = self._numeric_columns(rows)
        bullets = []
        for column in numeric_columns[:3]:
            values = [float(row[column]) for row in rows if row.get(column) is not None]
            if not values:
                continue
            bullets.append(
                f"{column}: min={min(values):,.2f}, max={max(values):,.2f}, "
                f"average={sum(values) / len(values):,.2f}"
            )
        leading_row = rows[0]
        leading_parts = [f"{key}={value}" for key, value in leading_row.items()]
        summary = f"Top row for {metric_name}: " + ", ".join(leading_parts[:5])
        return MetricNarrative(title=metric_name, summary=summary, bullets=bullets)

    @staticmethod
    def _numeric_columns(rows: list[dict[str, Any]]) -> list[str]:
        columns: list[str] = []
        for key in rows[0]:
            values = [row.get(key) for row in rows]
            if any(isinstance(value, int | float) for value in values):
                columns.append(key)
        return columns


def numeric_totals(rows: list[dict[str, Any]]) -> dict[str, float]:
    totals: dict[str, float] = {}
    for row in rows:
        for key, value in row.items():
            if isinstance(value, int | float):
                totals[key] = totals.get(key, 0.0) + float(value)
    return totals
