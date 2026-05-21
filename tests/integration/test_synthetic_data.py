import sqlite3
import tempfile
import unittest
from pathlib import Path

from scripts.generate_synthetic_bank_data import generate


class SyntheticDataTest(unittest.TestCase):
    def test_generate_synthetic_bank_data(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            db_path = Path(temp_dir) / "bank.db"

            generate(db_path, rows=250)

            with sqlite3.connect(db_path) as connection:
                account_count = connection.execute("SELECT COUNT(*) FROM accounts").fetchone()[0]
                loan_count = connection.execute("SELECT COUNT(*) FROM loans").fetchone()[0]

            self.assertEqual(account_count, 250)
            self.assertGreaterEqual(loan_count, 100)
