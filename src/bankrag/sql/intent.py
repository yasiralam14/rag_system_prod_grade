from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum


class SqlIntent(StrEnum):
    DEPOSIT_TRENDS = "deposit_trends"
    DELINQUENCY_SUMMARY = "delinquency_summary"
    CREDIT_RISK = "credit_risk"
    BRANCH_PERFORMANCE = "branch_performance"
    LOAN_PORTFOLIO = "loan_portfolio"
    TRANSACTION_MIX = "transaction_mix"
    UNKNOWN = "unknown"


@dataclass(frozen=True)
class IntentMatch:
    intent: SqlIntent
    confidence: float
    rationale: str


class SqlIntentClassifier:
    def classify(self, question: str) -> IntentMatch:
        lowered = question.lower()
        scores = {
            SqlIntent.DEPOSIT_TRENDS: self._score(
                lowered, ["deposit", "balance", "account", "checking", "savings"]
            ),
            SqlIntent.DELINQUENCY_SUMMARY: self._score(
                lowered, ["delinquency", "past due", "late", "dpd", "noncurrent"]
            ),
            SqlIntent.CREDIT_RISK: self._score(
                lowered, ["risk", "default", "expected loss", "credit score", "watchlist"]
            ),
            SqlIntent.BRANCH_PERFORMANCE: self._score(
                lowered, ["branch", "region", "state", "city", "market"]
            ),
            SqlIntent.LOAN_PORTFOLIO: self._score(
                lowered, ["loan", "principal", "outstanding", "commercial", "mortgage"]
            ),
            SqlIntent.TRANSACTION_MIX: self._score(
                lowered, ["transaction", "wire", "ach", "card", "channel"]
            ),
        }
        intent, score = max(scores.items(), key=lambda item: item[1])
        if score <= 0:
            return IntentMatch(
                intent=SqlIntent.UNKNOWN,
                confidence=0.0,
                rationale="No structured banking metric intent matched the question.",
            )
        confidence = min(0.95, 0.35 + score * 0.2)
        return IntentMatch(
            intent=intent,
            confidence=confidence,
            rationale=f"Matched {score} structured banking keyword group(s).",
        )

    @staticmethod
    def _score(question: str, keywords: list[str]) -> int:
        return sum(1 for keyword in keywords if keyword in question)
