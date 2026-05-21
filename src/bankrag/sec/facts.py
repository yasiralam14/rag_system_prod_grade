from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class CompanyFact:
    taxonomy: str
    tag: str
    label: str
    value: float | int
    unit: str
    fiscal_year: int
    fiscal_period: str
    filed: str
    form: str


def extract_recent_facts(
    company_facts: dict[str, Any],
    tags: set[str],
    periods: set[str] | None = None,
    forms: set[str] | None = None,
    limit_per_tag: int = 8,
) -> list[CompanyFact]:
    periods = periods or {"Q1", "Q2", "Q3", "Q4", "FY"}
    forms = forms or {"10-Q", "10-K"}
    facts: list[CompanyFact] = []
    for taxonomy, taxonomy_facts in company_facts.get("facts", {}).items():
        for tag, payload in taxonomy_facts.items():
            if tag not in tags:
                continue
            label = payload.get("label", tag)
            units = payload.get("units", {})
            for unit, values in units.items():
                filtered = [
                    item
                    for item in values
                    if item.get("form") in forms and item.get("fp") in periods and "val" in item
                ]
                filtered.sort(key=lambda item: item.get("filed", ""), reverse=True)
                for item in filtered[:limit_per_tag]:
                    facts.append(
                        CompanyFact(
                            taxonomy=taxonomy,
                            tag=tag,
                            label=label,
                            value=item["val"],
                            unit=unit,
                            fiscal_year=int(item.get("fy") or 0),
                            fiscal_period=item.get("fp", ""),
                            filed=item.get("filed", ""),
                            form=item.get("form", ""),
                        )
                    )
    return facts
