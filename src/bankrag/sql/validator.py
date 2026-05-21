from __future__ import annotations

import re
from dataclasses import dataclass

from bankrag.sql.schema import ALLOWED_TABLES

DENIED_KEYWORDS = {
    "alter",
    "attach",
    "copy",
    "create",
    "delete",
    "drop",
    "grant",
    "insert",
    "merge",
    "pragma",
    "replace",
    "revoke",
    "truncate",
    "update",
    "vacuum",
}

TABLE_RE = re.compile(r"\b(?:from|join)\s+([a-zA-Z_][a-zA-Z0-9_]*)", re.IGNORECASE)
LIMIT_RE = re.compile(r"\blimit\s+\d+\b", re.IGNORECASE)


class SqlValidationError(ValueError):
    pass


@dataclass(frozen=True)
class SqlValidator:
    allowed_tables: set[str] | None = None
    max_rows: int = 500

    def validate(self, sql: str) -> str:
        normalized = " ".join(sql.strip().split())
        if not normalized:
            raise SqlValidationError("SQL query is empty")
        if normalized.count(";") > 1 or (";" in normalized and not normalized.endswith(";")):
            raise SqlValidationError("Only one SQL statement is allowed")
        normalized = normalized.rstrip(";")
        lowered = normalized.lower()
        first = lowered.split(maxsplit=1)[0]
        if first not in {"select", "with"}:
            raise SqlValidationError("Only read-only SELECT/WITH queries are allowed")
        tokens = set(re.findall(r"[a-zA-Z_]+", lowered))
        denied = sorted(tokens & DENIED_KEYWORDS)
        if denied:
            raise SqlValidationError(f"Denied SQL keyword(s): {', '.join(denied)}")
        allowed = self.allowed_tables or ALLOWED_TABLES
        tables = {match.lower() for match in TABLE_RE.findall(normalized)}
        unknown = sorted(table for table in tables if table not in allowed)
        if unknown:
            raise SqlValidationError(f"Table(s) are not allowlisted: {', '.join(unknown)}")
        if not LIMIT_RE.search(normalized):
            normalized = f"{normalized} LIMIT {self.max_rows}"
        return normalized
