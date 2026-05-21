from __future__ import annotations

from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class MemoInput:
    title: str
    question: str
    findings: list[str]
    citations: list[dict[str, Any]]
    sql_metrics: list[dict[str, Any]] = field(default_factory=list)
    macro_context: list[dict[str, Any]] = field(default_factory=list)
    confidence: float = 0.0


class RiskMemoGenerator:
    def render_markdown(self, memo: MemoInput) -> str:
        lines = [
            f"# {memo.title}",
            "",
            f"Generated: {datetime.now(UTC).date().isoformat()}",
            "",
            "## Analyst Question",
            "",
            memo.question,
            "",
            "## Executive View",
            "",
        ]
        lines.extend(f"- {finding}" for finding in memo.findings)
        lines.extend(["", "## Structured Metrics", ""])
        if memo.sql_metrics:
            lines.extend(self._table(memo.sql_metrics))
        else:
            lines.append("No structured SQL metrics were available for this memo.")
        lines.extend(["", "## Macro Context", ""])
        if memo.macro_context:
            lines.extend(self._table(memo.macro_context))
        else:
            lines.append("No macro observations were attached.")
        lines.extend(["", "## Filing Citations", ""])
        if memo.citations:
            for idx, citation in enumerate(memo.citations, start=1):
                lines.append(
                    f"{idx}. {citation.get('company', 'Unknown')} "
                    f"{citation.get('filing_date', '')} "
                    f"{citation.get('section', '')}: {citation.get('source_url', '')}"
                )
        else:
            lines.append("No filing citations available. Treat filing claims as unsupported.")
        lines.extend(["", "## Confidence", "", f"{memo.confidence:.2f}"])
        return "\n".join(lines).strip() + "\n"

    def write_markdown(self, memo: MemoInput, path: str | Path) -> Path:
        output_path = Path(path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(self.render_markdown(memo), encoding="utf-8")
        return output_path

    @staticmethod
    def _table(rows: list[dict[str, Any]]) -> list[str]:
        if not rows:
            return []
        columns = list(rows[0].keys())
        lines = [
            "| " + " | ".join(columns) + " |",
            "| " + " | ".join("---" for _ in columns) + " |",
        ]
        for row in rows:
            lines.append("| " + " | ".join(str(row.get(column, "")) for column in columns) + " |")
        return lines
