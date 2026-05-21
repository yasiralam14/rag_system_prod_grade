from __future__ import annotations

from dataclasses import asdict

from fastapi import FastAPI

from apps.api.dependencies import get_chat_model, get_fred_client, get_sec_client, get_vector_store
from apps.api.models import AskRequest, AskResponse, PlanRequest
from bankrag.agents import AgentPlanner, AnalystOrchestrator
from bankrag.config import get_settings
from bankrag.observability import configure_logging
from bankrag.retrieval import RagService

settings = get_settings()
configure_logging(settings.log_level)

app = FastAPI(
    title="Banking Analyst AI Copilot",
    version="0.1.0",
    description="SEC filing RAG, safe SQL, macro context, guardrails, and risk memo generation.",
)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "model": settings.openrouter_model}


@app.post("/plan")
def plan(request: PlanRequest) -> dict:
    planner = AgentPlanner()
    return asdict(planner.plan(request.question))


@app.post("/ask", response_model=AskResponse)
def ask(request: AskRequest) -> AskResponse:
    rag = RagService(get_vector_store(), get_chat_model())
    orchestrator = AnalystOrchestrator(
        settings=settings,
        rag_service=rag,
        sql_database_path=request.sql_database_path,
        sec_client=get_sec_client() if request.use_external_data else None,
        fred_client=get_fred_client() if request.use_external_data else None,
    )
    result = orchestrator.run(request.question, generate_report=request.generate_report)

    return AskResponse(
        answer=result.answer,
        plan=asdict(result.plan),
        evidence={
            "sql": result.evidence.sql,
            "sec_facts": result.evidence.sec_facts,
            "macro": result.evidence.macro,
            "findings": result.evidence.findings,
            "errors": result.evidence.errors,
        },
        citations=[
            asdict(citation)
            for citation in (result.evidence.rag.citations if result.evidence.rag else [])
        ],
        confidence=result.confidence,
        guardrails=result.guardrails,
        trace=result.trace,
        cost=result.cost,
        report_markdown=result.report_markdown,
    )
