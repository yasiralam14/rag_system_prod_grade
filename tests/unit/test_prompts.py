import unittest

from bankrag.prompts import default_prompt_registry


class PromptRegistryTest(unittest.TestCase):
    def test_prompt_registry_renders_required_variables(self) -> None:
        prompt = default_prompt_registry().get("filing_rag_answer")

        rendered = prompt.render_user(question="What changed?", context="[1] Filing text")

        self.assertIn("What changed?", rendered)
        self.assertIn("Filing text", rendered)

    def test_prompt_registry_rejects_missing_variables(self) -> None:
        prompt = default_prompt_registry().get("risk_memo")

        with self.assertRaises(ValueError):
            prompt.render_user(question="Only one variable")
