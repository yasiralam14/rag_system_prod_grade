from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any

from bankrag.fred.client import FredClient, MacroObservation

DEFAULT_BANKING_SERIES = {
    "FEDFUNDS": "Federal funds effective rate",
    "UNRATE": "Unemployment rate",
    "CPIAUCSL": "Consumer price index",
}


@dataclass(frozen=True)
class MacroSeriesSummary:
    series_id: str
    label: str
    latest_date: str | None
    latest_value: float | None
    previous_value: float | None
    delta: float | None
    observations: list[MacroObservation]

    def to_public_dict(self) -> dict[str, Any]:
        return {
            "series_id": self.series_id,
            "label": self.label,
            "latest_date": self.latest_date,
            "latest_value": self.latest_value,
            "previous_value": self.previous_value,
            "delta": self.delta,
            "observations": [asdict(observation) for observation in self.observations],
        }


class MacroContextService:
    def __init__(self, fred_client: FredClient):
        self.fred_client = fred_client

    def banking_context(
        self,
        series: dict[str, str] | None = None,
        *,
        limit: int = 6,
    ) -> list[MacroSeriesSummary]:
        series = series or DEFAULT_BANKING_SERIES
        summaries: list[MacroSeriesSummary] = []
        for series_id, label in series.items():
            observations = self.fred_client.observations(series_id, limit=limit)
            summaries.append(summarize_macro_series(series_id, label, observations))
        return summaries


def summarize_macro_series(
    series_id: str,
    label: str,
    observations: list[MacroObservation],
) -> MacroSeriesSummary:
    non_null = [observation for observation in observations if observation.value is not None]
    latest = non_null[0] if non_null else None
    previous = non_null[1] if len(non_null) > 1 else None
    delta = None
    if latest is not None and previous is not None:
        delta = latest.value - previous.value
    return MacroSeriesSummary(
        series_id=series_id,
        label=label,
        latest_date=latest.date if latest else None,
        latest_value=latest.value if latest else None,
        previous_value=previous.value if previous else None,
        delta=delta,
        observations=observations,
    )


def macro_bullets(summaries: list[MacroSeriesSummary]) -> list[str]:
    bullets: list[str] = []
    for summary in summaries:
        if summary.latest_value is None:
            bullets.append(f"{summary.label}: latest value unavailable.")
            continue
        if summary.delta is None:
            bullets.append(f"{summary.label}: latest value {summary.latest_value:.2f}.")
            continue
        direction = "up" if summary.delta > 0 else "down" if summary.delta < 0 else "flat"
        bullets.append(
            f"{summary.label}: {summary.latest_value:.2f}, {direction} "
            f"{abs(summary.delta):.2f} from prior observation."
        )
    return bullets
