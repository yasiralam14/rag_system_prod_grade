from __future__ import annotations

import json
import urllib.parse
import urllib.request
from dataclasses import dataclass


@dataclass(frozen=True)
class MacroObservation:
    series_id: str
    date: str
    value: float | None


class FredClient:
    def __init__(self, api_key: str | None, base_url: str = "https://api.stlouisfed.org/fred"):
        self.api_key = api_key
        self.base_url = base_url

    def observations(self, series_id: str, limit: int = 12) -> list[MacroObservation]:
        if not self.api_key:
            return self._sample_observations(series_id, limit)
        query = urllib.parse.urlencode(
            {
                "series_id": series_id,
                "api_key": self.api_key,
                "file_type": "json",
                "sort_order": "desc",
                "limit": limit,
            }
        )
        url = f"{self.base_url}/series/observations?{query}"
        with urllib.request.urlopen(url, timeout=30) as response:
            payload = json.loads(response.read().decode("utf-8"))
        return [
            MacroObservation(
                series_id=series_id,
                date=item["date"],
                value=None if item["value"] == "." else float(item["value"]),
            )
            for item in payload.get("observations", [])
        ]

    @staticmethod
    def _sample_observations(series_id: str, limit: int) -> list[MacroObservation]:
        samples = {
            "FEDFUNDS": [5.33, 5.33, 5.33, 5.12, 4.83, 4.58],
            "UNRATE": [3.9, 3.8, 3.8, 3.7, 3.7, 3.6],
            "CPIAUCSL": [313.5, 312.9, 312.3, 311.8, 311.1, 310.4],
        }
        values = samples.get(series_id, [None] * limit)
        return [
            MacroObservation(series_id=series_id, date=f"sample-{idx + 1}", value=value)
            for idx, value in enumerate(values[:limit])
        ]
