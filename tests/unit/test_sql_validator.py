import unittest

from bankrag.sql import SqlValidationError, SqlValidator


class SqlValidatorTest(unittest.TestCase):
    def test_sql_validator_adds_limit(self) -> None:
        sql = SqlValidator(max_rows=25).validate("select * from loans")

        self.assertTrue(sql.lower().endswith("limit 25"))

    def test_sql_validator_rejects_mutation(self) -> None:
        with self.assertRaises(SqlValidationError):
            SqlValidator().validate("delete from loans")

    def test_sql_validator_rejects_unknown_table(self) -> None:
        with self.assertRaises(SqlValidationError):
            SqlValidator().validate("select * from payroll")
