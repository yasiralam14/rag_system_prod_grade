import unittest

from bankrag.guardrails import NumericClaimValidator
from bankrag.observability import CostEstimator


class NumericCostsTest(unittest.TestCase):
    def test_numeric_claim_validator_finds_unmatched_number(self) -> None:
        check = NumericClaimValidator().validate("Losses were 999.", [{"losses": 100.0}])

        self.assertFalse(check.passed)
        self.assertEqual(check.unmatched_numbers, ["999"])

    def test_cost_estimator_returns_zero_for_free_model(self) -> None:
        estimate = CostEstimator().estimate(
            model="deepseek/deepseek-v4-flash:free",
            prompt="hello",
            completion="world",
        )

        self.assertEqual(estimate.estimated_cost_usd, 0.0)
