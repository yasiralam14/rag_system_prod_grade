from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class AskRequest(BaseModel):
    question: str = Field(min_length=3)
    generate_report: bool = False
    use_external_data: bool = False
    sql_database_path: str = "data/processed/synthetic_bank.db"


class AskResponse(BaseModel):
    answer: str
    plan: dict[str, Any]
    evidence: dict[str, Any]
    citations: list[dict[str, Any]]
    confidence: float
    guardrails: dict[str, Any]
    trace: dict[str, Any]
    cost: dict[str, Any] | None = None
    report_markdown: str | None = None


class PlanRequest(BaseModel):
    question: str = Field(min_length=3)
