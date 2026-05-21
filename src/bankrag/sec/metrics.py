from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any

from bankrag.data import BANK_COMPANIES
from bankrag.sec.client import SecClient
from bankrag.sec.facts import CompanyFact, extract_recent_facts

BANKING_FACT_TAGS = {
    "Deposits",
    "InterestBearingDeposits",
    "NoninterestBearingDeposits",
    "AllowanceForCreditLosses",
    "ProvisionForLoanLeaseAndOtherLosses",
    "CashAndDueFromBanks",
    "AvailableForSaleSecuritiesDebtSecurities",
    "FederalFundsSoldAndSecuritiesPurchasedUnderAgreementsToResell",
    "ShortTermBorrowings",
    "LongTermDebt",
    "TotalAssets",
    "TotalLiabilities",
}


@dataclass(frozen=True)
class FactTrendPoint:
    ticker: str
    company: str
    tag: str
    label: str
    fiscal_year: int
    fiscal_period: str
    filed: str
    form: str
    value: float | int
    unit: str


@dataclass(frozen=True)
class FactTrend:
    ticker: str
    tag: str
    label: str
    points: list[FactTrendPoint]
    latest_value: float | int | None
    previous_value: float | int | None
    delta: float | None
    percent_change: float | None

    def to_public_dict(self) -> dict[str, Any]:
        return {
            "ticker": self.ticker,
            "tag": self.tag,
            "label": self.label,
            "latest_value": self.latest_value,
            "previous_value": self.previous_value,
            "delta": self.delta,
            "percent_change": self.percent_change,
            "points": [asdict(point) for point in self.points],
        }


class SecFactService:
    def __init__(self, sec_client: SecClient):
        self.sec_client = sec_client

    def trend_for_ticker(
        self,
        ticker: str,
        *,
        tags: set[str] | None = None,
        limit_per_tag: int = 4,
    ) -> list[FactTrend]:
        company = BANK_COMPANIES[ticker]
        payload = self.sec_client.company_facts(company["cik"])
        facts = extract_recent_facts(
            payload,
            tags or BANKING_FACT_TAGS,
            periods={"Q1", "Q2", "Q3", "Q4", "FY"},
            forms={"10-Q", "10-K"},
            limit_per_tag=limit_per_tag,
        )
        return build_fact_trends(ticker=ticker, company=company["name"], facts=facts)


def build_fact_trends(ticker: str, company: str, facts: list[CompanyFact]) -> list[FactTrend]:
    grouped: dict[str, list[FactTrendPoint]] = {}
    labels: dict[str, str] = {}
    for fact in facts:
        labels[fact.tag] = fact.label
        grouped.setdefault(fact.tag, []).append(
            FactTrendPoint(
                ticker=ticker,
                company=company,
                tag=fact.tag,
                label=fact.label,
                fiscal_year=fact.fiscal_year,
                fiscal_period=fact.fiscal_period,
                filed=fact.filed,
                form=fact.form,
                value=fact.value,
                unit=fact.unit,
            )
        )

    trends: list[FactTrend] = []
    for tag, points in grouped.items():
        ordered = sorted(points, key=lambda point: point.filed, reverse=True)
        latest = ordered[0].value if ordered else None
        previous = ordered[1].value if len(ordered) > 1 else None
        delta = _safe_delta(latest, previous)
        trends.append(
            FactTrend(
                ticker=ticker,
                tag=tag,
                label=labels.get(tag, tag),
                points=ordered,
                latest_value=latest,
                previous_value=previous,
                delta=delta,
                percent_change=_safe_percent_change(delta, previous),
            )
        )
    return sorted(trends, key=lambda trend: trend.tag)


def summarize_trends(trends: list[FactTrend]) -> list[str]:
    summaries: list[str] = []
    for trend in trends:
        if trend.latest_value is None:
            continue
        if trend.delta is None:
            summaries.append(
                f"{trend.ticker} {trend.label} latest value is {trend.latest_value:,.0f}."
            )
            continue
        direction = (
            "increased" if trend.delta > 0 else "decreased" if trend.delta < 0 else "was flat"
        )
        pct = "" if trend.percent_change is None else f" ({trend.percent_change:.2%})"
        summaries.append(
            f"{trend.ticker} {trend.label} {direction} by {abs(trend.delta):,.0f}{pct} "
            f"versus the previous filing point."
        )
    return summaries


def _safe_delta(latest: float | int | None, previous: float | int | None) -> float | None:
    if latest is None or previous is None:
        return None
    return float(latest) - float(previous)


def _safe_percent_change(delta: float | None, previous: float | int | None) -> float | None:
    if delta is None or previous in (None, 0):
        return None
    return delta / float(previous)
