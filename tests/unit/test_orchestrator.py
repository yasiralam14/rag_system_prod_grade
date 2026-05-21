import tempfile
import unittest
from pathlib import Path

from scripts.generate_synthetic_bank_data import generate

from bankrag.agents import AnalystOrchestrator
from bankrag.config import get_settings
from bankrag.retrieval import RagService, build_sample_filing_store


class OrchestratorTest(unittest.TestCase):
    def test_orchestrator_combines_rag_and_sql(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            db_path = Path(temp_dir) / "bank.db"
            generate(db_path, rows=150)
            orchestrator = AnalystOrchestrator(
                settings=get_settings(),
                rag_service=RagService(build_sample_filing_store()),
                sql_database_path=str(db_path),
            )

            response = orchestrator.run(
                "Compare JPMorgan liquidity and summarize delinquency exposure.",
                generate_report=True,
            )

            self.assertIn("rag", {tool.tool for tool in response.plan.tools})
            self.assertIn("sql", {tool.tool for tool in response.plan.tools})
            self.assertIsNotNone(response.evidence.sql)
            self.assertIsNotNone(response.report_markdown)
            self.assertIn("numeric_claims", response.guardrails)
