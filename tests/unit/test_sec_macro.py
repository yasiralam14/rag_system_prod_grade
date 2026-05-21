import unittest

from bankrag.fred import MacroObservation, macro_bullets
from bankrag.fred.macro import summarize_macro_series
from bankrag.sec.facts import CompanyFact
from bankrag.sec.metrics import build_fact_trends, summarize_trends


class SecMacroTest(unittest.TestCase):
    def test_fact_trend_calculates_delta(self) -> None:
        trends = build_fact_trends(
            ticker="JPM",
            company="JPMorgan Chase & Co.",
            facts=[
                CompanyFact(
                    "us-gaap",
                    "Deposits",
                    "Deposits",
                    110,
                    "USD",
                    2025,
                    "Q2",
                    "2025-08-01",
                    "10-Q",
                ),
                CompanyFact(
                    "us-gaap",
                    "Deposits",
                    "Deposits",
                    100,
                    "USD",
                    2025,
                    "Q1",
                    "2025-05-01",
                    "10-Q",
                ),
            ],
        )

        self.assertEqual(trends[0].delta, 10)
        self.assertIn("increased", summarize_trends(trends)[0])

    def test_macro_summary_calculates_direction(self) -> None:
        summary = summarize_macro_series(
            "FEDFUNDS",
            "Federal funds effective rate",
            [
                MacroObservation("FEDFUNDS", "2025-02-01", 5.0),
                MacroObservation("FEDFUNDS", "2025-01-01", 4.75),
            ],
        )

        self.assertEqual(summary.delta, 0.25)
        self.assertIn("up", macro_bullets([summary])[0])
