from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any

from bankrag.sql.executor import SqlExecutionResult, SqlExecutor
from bankrag.sql.intent import IntentMatch, SqlIntent, SqlIntentClassifier
from bankrag.sql.query_builder import BankingQueryBuilder, QueryTemplate
from bankrag.sql.validator import SqlValidationError


@dataclass(frozen=True)
class SqlAgentResult:
    question: str
    intent: IntentMatch
    template: QueryTemplate | None
    sql: str | None
    rows: list[dict[str, Any]]
    row_count: int
    elapsed_ms: float
    error: str | None = None

    def to_public_dict(self) -> dict[str, Any]:
        return {
            "question": self.question,
            "intent": asdict(self.intent),
            "template": asdict(self.template) if self.template else None,
            "sql": self.sql,
            "rows": self.rows,
            "row_count": self.row_count,
            "elapsed_ms": self.elapsed_ms,
            "error": self.error,
        }


class SqlBankingAgent:
    def __init__(
        self,
        executor: SqlExecutor,
        classifier: SqlIntentClassifier | None = None,
        builder: BankingQueryBuilder | None = None,
    ):
        self.executor = executor
        self.classifier = classifier or SqlIntentClassifier()
        self.builder = builder or BankingQueryBuilder()

    def answer_with_metrics(self, question: str) -> SqlAgentResult:
        intent = self.classifier.classify(question)
        if intent.intent == SqlIntent.UNKNOWN:
            return SqlAgentResult(
                question=question,
                intent=intent,
                template=None,
                sql=None,
                rows=[],
                row_count=0,
                elapsed_ms=0.0,
                error="No safe structured-data intent was detected.",
            )

        template = self.builder.build(intent.intent)
        if template is None:
            return SqlAgentResult(
                question=question,
                intent=intent,
                template=None,
                sql=None,
                rows=[],
                row_count=0,
                elapsed_ms=0.0,
                error=f"No SQL template exists for intent {intent.intent}.",
            )

        try:
            execution: SqlExecutionResult = self.executor.execute(template.sql)
        except SqlValidationError as exc:
            return SqlAgentResult(
                question=question,
                intent=intent,
                template=template,
                sql=template.sql,
                rows=[],
                row_count=0,
                elapsed_ms=0.0,
                error=str(exc),
            )

        return SqlAgentResult(
            question=question,
            intent=intent,
            template=template,
            sql=execution.sql,
            rows=execution.rows,
            row_count=execution.row_count,
            elapsed_ms=execution.elapsed_ms,
        )
