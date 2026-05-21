from __future__ import annotations

from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

from bankrag.agents.planner import AgentPlan, AgentPlanner
from bankrag.config import Settings
from bankrag.fred import FredClient, MacroContextService
from bankrag.guardrails import NumericClaimValidator, assess_evidence, mask_synthetic_pii
from bankrag.observability import CostEstimator, RunTrace
from bankrag.reporting import MemoInput, RiskMemoGenerator
from bankrag.retrieval import RagAnswer, RagService
from bankrag.sec import SecClient, SecFactService
from bankrag.sql import BankingMetricNarrator, SqlBankingAgent, SqlExecutor, SqlValidator


@dataclass(frozen=True)
class AnalystEvidenceBundle:
    rag: RagAnswer | None = None
    sql: dict[str, Any] | None = None
    sec_facts: list[dict[str, Any]] = field(default_factory=list)
    macro: list[dict[str, Any]] = field(default_factory=list)
    findings: list[str] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class AnalystResponse:
    answer: str
    plan: AgentPlan
    evidence: AnalystEvidenceBundle
    confidence: float
    guardrails: dict[str, Any]
    trace: dict[str, Any]
    report_markdown: str | None = None
    cost: dict[str, Any] | None = None


class AnalystOrchestrator:
    def __init__(
        self,
        *,
        settings: Settings,
        rag_service: RagService,
        planner: AgentPlanner | None = None,
        sql_database_path: str | None = None,
        sec_client: SecClient | None = None,
        fred_client: FredClient | None = None,
    ):
        self.settings = settings
        self.rag_service = rag_service
        self.planner = planner or AgentPlanner()
        self.sql_database_path = sql_database_path or "data/processed/synthetic_bank.db"
        self.sec_client = sec_client
        self.fred_client = fred_client
        self.memo_generator = RiskMemoGenerator()
        self.cost_estimator = CostEstimator()
        self.numeric_validator = NumericClaimValidator()

    def run(self, question: str, *, generate_report: bool = False) -> AnalystResponse:
        plan = self.planner.plan(question)
        trace = RunTrace(
            query=question,
            model=self.settings.openrouter_model,
            index_version=self.settings.vector_collection,
        )
        trace.add("planned", tools=[tool.tool for tool in plan.tools])

        rag_answer: RagAnswer | None = None
        sql_payload: dict[str, Any] | None = None
        sec_facts: list[dict[str, Any]] = []
        macro: list[dict[str, Any]] = []
        findings: list[str] = []
        errors: list[str] = []

        if self._tool_selected(plan, "rag"):
            rag_answer = self.rag_service.answer(question, top_k=self.settings.retrieval_top_k)
            findings.append(mask_synthetic_pii(rag_answer.answer))
            trace.add("rag_completed", chunks=len(rag_answer.retrieved))

        if self._tool_selected(plan, "sql"):
            sql_payload = self._run_sql(question)
            if sql_payload.get("error"):
                errors.append(f"SQL agent: {sql_payload['error']}")
            elif sql_payload.get("rows"):
                metric = BankingMetricNarrator().summarize(
                    sql_payload["rows"],
                    metric_name=sql_payload.get("template", {}).get("name", "banking_metrics"),
                )
                findings.append(metric.summary)
                findings.extend(metric.bullets)
            trace.add("sql_completed", rows=sql_payload.get("row_count", 0))

        if self._tool_selected(plan, "sec_facts") and self.sec_client is not None:
            sec_facts = self._run_sec_facts(question)
            findings.extend(summarize_trends_from_payload(sec_facts)[:6])
            trace.add("sec_facts_completed", trends=len(sec_facts))

        if self._tool_selected(plan, "fred") and self.fred_client is not None:
            macro = self._run_macro_context()
            findings.extend(macro_bullets_from_payload(macro))
            trace.add("macro_completed", series=len(macro))

        retrieved = rag_answer.retrieved if rag_answer else []
        sql_rows = sql_payload.get("rows", []) if sql_payload else []
        evidence_decision = assess_evidence(
            retrieval_results=retrieved,
            sql_rows=sql_rows,
            required_citations=self._tool_selected(plan, "rag"),
        )

        answer = self._compose_answer(question, findings, errors)
        numeric_check = self.numeric_validator.validate(
            answer,
            sql_rows + self._fact_rows(sec_facts),
        )
        report_markdown = None
        if generate_report or plan.requires_report:
            report_markdown = self.memo_generator.render_markdown(
                MemoInput(
                    title="Quarterly Credit Risk Briefing",
                    question=question,
                    findings=findings or [answer],
                    citations=[
                        asdict(citation)
                        for citation in (rag_answer.citations if rag_answer else [])
                    ],
                    sql_metrics=sql_rows[:8],
                    macro_context=macro[:8],
                    confidence=evidence_decision.confidence,
                )
            )
            trace.add("report_generated", format="markdown")

        cost = self.cost_estimator.estimate(
            model=self.settings.openrouter_model,
            prompt=question,
            completion=answer,
        )
        bundle = AnalystEvidenceBundle(
            rag=rag_answer,
            sql=sql_payload,
            sec_facts=sec_facts,
            macro=macro,
            findings=findings,
            errors=errors,
        )
        guardrails = {
            "evidence": asdict(evidence_decision),
            "citations": rag_answer.citation_check if rag_answer else None,
            "numeric_claims": asdict(numeric_check),
        }
        return AnalystResponse(
            answer=answer,
            plan=plan,
            evidence=bundle,
            confidence=evidence_decision.confidence,
            guardrails=guardrails,
            trace=trace.to_dict(),
            report_markdown=report_markdown,
            cost=asdict(cost),
        )

    def _run_sql(self, question: str) -> dict[str, Any]:
        path = Path(self.sql_database_path)
        if not path.exists():
            return {
                "error": f"Synthetic database not found at {path}. Run `make seed` first.",
                "rows": [],
                "row_count": 0,
            }
        agent = SqlBankingAgent(
            SqlExecutor(
                str(path),
                validator=SqlValidator(max_rows=self.settings.max_sql_rows),
            )
        )
        return agent.answer_with_metrics(question).to_public_dict()

    def _run_sec_facts(self, question: str) -> list[dict[str, Any]]:
        if self.sec_client is None:
            return []
        tickers = self._extract_tickers(question)
        service = SecFactService(self.sec_client)
        payload: list[dict[str, Any]] = []
        for ticker in tickers:
            try:
                payload.extend(trend.to_public_dict() for trend in service.trend_for_ticker(ticker))
            except Exception as exc:  # pragma: no cover - network-facing guard
                payload.append({"ticker": ticker, "error": str(exc)})
        return payload

    def _run_macro_context(self) -> list[dict[str, Any]]:
        if self.fred_client is None:
            return []
        service = MacroContextService(self.fred_client)
        return [summary.to_public_dict() for summary in service.banking_context()]

    @staticmethod
    def _compose_answer(question: str, findings: list[str], errors: list[str]) -> str:
        if not findings and errors:
            return "I could not produce a supported answer. " + " ".join(errors)
        if not findings:
            return "I do not have enough evidence to answer this question."
        lines = [f"Question: {question}", "", "Supported findings:"]
        lines.extend(f"- {finding}" for finding in findings[:10])
        if errors:
            lines.append("")
            lines.append("Limitations:")
            lines.extend(f"- {error}" for error in errors)
        return "\n".join(lines)

    @staticmethod
    def _tool_selected(plan: AgentPlan, tool_name: str) -> bool:
        return any(tool.tool == tool_name for tool in plan.tools)

    @staticmethod
    def _extract_tickers(question: str) -> list[str]:
        lowered = question.lower()
        tickers: list[str] = []
        if "jpmorgan" in lowered or "jpm" in lowered:
            tickers.append("JPM")
        if "bank of america" in lowered or "bac" in lowered:
            tickers.append("BAC")
        if "wells" in lowered or "wfc" in lowered:
            tickers.append("WFC")
        if "citi" in lowered or "citigroup" in lowered:
            tickers.append("C")
        if "goldman" in lowered or "gs" in lowered:
            tickers.append("GS")
        return tickers or ["JPM", "BAC"]

    @staticmethod
    def _fact_rows(sec_facts: list[dict[str, Any]]) -> list[dict[str, Any]]:
        rows: list[dict[str, Any]] = []
        for trend in sec_facts:
            if "latest_value" in trend:
                rows.append(
                    {
                        "latest_value": trend.get("latest_value"),
                        "previous_value": trend.get("previous_value"),
                        "delta": trend.get("delta"),
                        "percent_change": trend.get("percent_change"),
                    }
                )
        return rows


def summarize_trends_from_payload(payload: list[dict[str, Any]]) -> list[str]:
    lines: list[str] = []
    for trend in payload:
        if trend.get("error"):
            lines.append(f"{trend.get('ticker')}: SEC facts unavailable ({trend['error']}).")
            continue
        latest = trend.get("latest_value")
        if latest is None:
            continue
        delta = trend.get("delta")
        if delta is None:
            lines.append(f"{trend['ticker']} {trend['label']} latest value is {latest:,.0f}.")
            continue
        direction = "increased" if delta > 0 else "decreased" if delta < 0 else "was flat"
        lines.append(
            f"{trend['ticker']} {trend['label']} {direction} by {abs(delta):,.0f} "
            "versus the previous filing point."
        )
    return lines


def macro_bullets_from_payload(payload: list[dict[str, Any]]) -> list[str]:
    lines: list[str] = []
    for row in payload:
        latest = row.get("latest_value")
        if latest is None:
            lines.append(f"{row.get('label', row.get('series_id'))}: latest value unavailable.")
            continue
        delta = row.get("delta")
        if delta is None:
            lines.append(f"{row['label']}: latest value {latest:.2f}.")
            continue
        direction = "up" if delta > 0 else "down" if delta < 0 else "flat"
        lines.append(f"{row['label']}: {latest:.2f}, {direction} {abs(delta):.2f} from prior.")
    return lines
