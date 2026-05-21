import unittest

from bankrag.agents import AgentPlanner


class PlannerTest(unittest.TestCase):
    def test_planner_routes_complex_bank_question(self) -> None:
        plan = AgentPlanner().plan(
            "Compare JPMorgan and Bank of America's deposit trends, credit loss provisions, "
            "and liquidity risk over the last 4 quarters. Cite filings and generate a memo."
        )

        tools = {tool.tool for tool in plan.tools}
        self.assertIn("rag", tools)
        self.assertIn("sec_facts", tools)
        self.assertIn("report", tools)
        self.assertTrue(plan.requires_report)
        self.assertTrue(plan.reasoning_trace)
