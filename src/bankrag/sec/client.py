from __future__ import annotations

import json
import time
import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class SecClient:
    user_agent: str
    rate_limit_seconds: float = 0.12
    base_url: str = "https://data.sec.gov"

    def _get_json(self, path: str) -> dict[str, Any]:
        url = f"{self.base_url}{path}"
        request = urllib.request.Request(
            url,
            headers={
                "User-Agent": self.user_agent,
                "Accept-Encoding": "gzip, deflate",
                "Accept": "application/json",
            },
        )
        time.sleep(self.rate_limit_seconds)
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                return json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            body = exc.read().decode("utf-8", errors="replace")
            raise RuntimeError(f"SEC request failed {exc.code} for {url}: {body[:300]}") from exc

    def submissions(self, cik: str) -> dict[str, Any]:
        return self._get_json(f"/submissions/CIK{cik.zfill(10)}.json")

    def company_facts(self, cik: str) -> dict[str, Any]:
        return self._get_json(f"/api/xbrl/companyfacts/CIK{cik.zfill(10)}.json")

    def recent_filings(
        self,
        cik: str,
        forms: set[str] | None = None,
        limit: int = 20,
    ) -> list[dict]:
        forms = forms or {"10-K", "10-Q"}
        submissions = self.submissions(cik)
        recent = submissions.get("filings", {}).get("recent", {})
        rows = []
        for idx, form in enumerate(recent.get("form", [])):
            if form not in forms:
                continue
            accession = recent["accessionNumber"][idx]
            primary_doc = recent["primaryDocument"][idx]
            accession_nodash = accession.replace("-", "")
            rows.append(
                {
                    "form": form,
                    "accession": accession,
                    "filing_date": recent["filingDate"][idx],
                    "report_date": recent.get("reportDate", [""])[idx],
                    "primary_document": primary_doc,
                    "document_url": (
                        f"https://www.sec.gov/Archives/edgar/data/{int(cik)}/"
                        f"{accession_nodash}/{primary_doc}"
                    ),
                }
            )
            if len(rows) >= limit:
                break
        return rows
