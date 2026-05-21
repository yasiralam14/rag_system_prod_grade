import sqlite3
import tempfile
import unittest
from pathlib import Path

from scripts.generate_synthetic_bank_data import generate

from bankrag.sql import SqlBankingAgent, SqlExecutor, SqlIntent, SqlIntentClassifier


class SqlAgentTest(unittest.TestCase):
    def test_intent_classifier_detects_delinquency(self) -> None:
        match = SqlIntentClassifier().classify("Show delinquency exposure and expected losses")

        self.assertEqual(match.intent, SqlIntent.DELINQUENCY_SUMMARY)
        self.assertGreater(match.confidence, 0.0)

    def test_sql_agent_executes_template(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            db_path = Path(temp_dir) / "bank.db"
            generate(db_path, rows=150)

            result = SqlBankingAgent(SqlExecutor(str(db_path))).answer_with_metrics(
                "Summarize delinquency exposure and expected losses"
            )

            self.assertIsNone(result.error)
            self.assertGreater(result.row_count, 0)
            self.assertIn("delinquencies", result.sql)

    def test_generated_database_has_risk_bands(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            db_path = Path(temp_dir) / "bank.db"
            generate(db_path, rows=150)

            with sqlite3.connect(db_path) as connection:
                rows = connection.execute("SELECT DISTINCT risk_band FROM risk_scores").fetchall()
                bands = {row[0] for row in rows}

            self.assertTrue(bands <= {"low", "medium", "high"})
