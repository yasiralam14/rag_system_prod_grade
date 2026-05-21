import unittest

from bankrag.guardrails import mask_synthetic_pii, validate_citations


class GuardrailsTest(unittest.TestCase):
    def test_validate_citations_requires_bracket_reference(self) -> None:
        result = validate_citations("Claim without citation.", [object()])

        self.assertFalse(result["passed"])
        self.assertEqual(result["reason"], "answer_missing_bracket_citations")

    def test_validate_citations_accepts_valid_reference(self) -> None:
        result = validate_citations("Claim with citation [1].", [object()])

        self.assertTrue(result["passed"])

    def test_mask_synthetic_pii(self) -> None:
        masked = mask_synthetic_pii("jane@example.com 212-555-1212 123-45-6789")

        self.assertIn("[EMAIL_MASKED]", masked)
        self.assertIn("[PHONE_MASKED]", masked)
        self.assertIn("[SSN_MASKED]", masked)
