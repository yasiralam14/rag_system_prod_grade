from __future__ import annotations

import re
from dataclasses import dataclass


@dataclass(frozen=True)
class ToolCall:
    tool: str
    reason: str


@dataclass(frozen=True)
class AgentPlan:
    query: str
    tools: list[ToolCall]
    reasoning_trace: list[str]
    requires_report: bool


class AgentPlanner:
    """Rule-first planner with a public reasoning trace.

    The trace explains routing decisions at a high level without exposing hidden
    chain-of-thought or model internals.
    """

    def plan(self, query: str) -> AgentPlan:
        lowered = query.lower()
        tools: list[ToolCall] = []
        trace: list[str] = []

        if self._needs_filings(lowered):
            tools.append(
                ToolCall("rag", "Question asks about filing-backed narrative risk evidence.")
            )
            trace.append("Use filing RAG for cited textual evidence.")

        if self._needs_sql(lowered):
            tools.append(
                ToolCall(
                    "sql",
                    "Question asks for customer, loan, delinquency, or transaction metrics.",
                )
            )
            trace.append("Use safe SQL for synthetic banking metrics.")

        if self._needs_sec_facts(lowered):
            tools.append(
                ToolCall("sec_facts", "Question asks for structured company financial metrics.")
            )
            trace.append("Use SEC company facts for structured XBRL values.")

        if self._needs_macro(lowered):
            tools.append(ToolCall("fred", "Question needs macroeconomic context."))
            trace.append("Use FRED macro series for rate, labor, inflation, or credit context.")

        requires_report = bool(re.search(r"\b(memo|briefing|report|ppt|pdf|markdown)\b", lowered))
        if requires_report:
            tools.append(ToolCall("report", "Question requests a generated analyst deliverable."))
            trace.append("Generate a concise risk memo from gathered evidence.")

        if not tools:
            tools.append(
                ToolCall("rag", "Default to retrieval because banking risk answers need evidence.")
            )
            trace.append("Default to retrieval and require citations before answering.")

        return AgentPlan(
            query=query,
            tools=tools,
            reasoning_trace=trace,
            requires_report=requires_report,
        )

    @staticmethod
    def _needs_filings(query: str) -> bool:
        return any(
            term in query
            for term in [
                "filing",
                "10-k",
                "10-q",
                "risk",
                "liquidity",
                "mda",
                "md&a",
                "credit loss",
                "provision",
                "deposit trend",
            ]
        )

    @staticmethod
    def _needs_sql(query: str) -> bool:
        return any(
            term in query
            for term in [
                "customer",
                "loan",
                "payment",
                "delinquency",
                "transaction",
                "branch",
                "risk score",
                "portfolio",
            ]
        )

    @staticmethod
    def _needs_sec_facts(query: str) -> bool:
        return any(
            term in query
            for term in [
                "deposit",
                "allowance",
                "provision",
                "assets",
                "liabilities",
                "xbrl",
                "structured",
                "last 4 quarters",
            ]
        )

    @staticmethod
    def _needs_macro(query: str) -> bool:
        return any(
            term in query
            for term in [
                "fed",
                "fred",
                "interest rate",
                "rates",
                "unemployment",
                "cpi",
                "inflation",
                "macro",
                "credit conditions",
            ]
        )
