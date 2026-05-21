from __future__ import annotations

import sqlite3
import time
from dataclasses import dataclass
from typing import Any

from bankrag.sql.validator import SqlValidator


@dataclass(frozen=True)
class SqlExecutionResult:
    sql: str
    rows: list[dict[str, Any]]
    row_count: int
    elapsed_ms: float


class SqlExecutor:
    def __init__(self, database_path: str, validator: SqlValidator | None = None):
        self.database_path = database_path
        self.validator = validator or SqlValidator()

    def execute(self, sql: str) -> SqlExecutionResult:
        safe_sql = self.validator.validate(sql)
        started = time.perf_counter()
        with sqlite3.connect(self.database_path) as connection:
            connection.row_factory = sqlite3.Row
            cursor = connection.execute(safe_sql)
            rows = [dict(row) for row in cursor.fetchall()]
        elapsed_ms = round((time.perf_counter() - started) * 1000, 2)
        return SqlExecutionResult(
            sql=safe_sql,
            rows=rows,
            row_count=len(rows),
            elapsed_ms=elapsed_ms,
        )
