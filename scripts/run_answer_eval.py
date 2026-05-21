from __future__ import annotations

from dataclasses import asdict

from bankrag.agents import AnalystOrchestrator
from bankrag.config import get_settings
from bankrag.evals import DEFAULT_GOLDEN_CASES, check_answer_quality
from bankrag.retrieval import RagService, build_sample_filing_store


def main() -> None:
    settings = get_settings()
    orchestrator = AnalystOrchestrator(
        settings=settings,
        rag_service=RagService(build_sample_filing_store()),
    )
    rows = []
    for case in DEFAULT_GOLDEN_CASES:
        response = orchestrator.run(case.question, generate_report="report" in case.required_tools)
        quality = check_answer_quality(
            response.answer,
            expected_terms=case.expected_terms,
            citation_count=len(response.evidence.rag.citations) if response.evidence.rag else 0,
        )
        rows.append(
            {
                "case_id": case.case_id,
                "confidence": response.confidence,
                "quality": asdict(quality),
                "tools": [tool.tool for tool in response.plan.tools],
                "errors": response.evidence.errors,
            }
        )
    for row in rows:
        print(row)


if __name__ == "__main__":
    main()
