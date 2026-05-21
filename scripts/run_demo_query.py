from __future__ import annotations

import argparse
from dataclasses import asdict

from bankrag.agents import AgentPlanner
from bankrag.guardrails import assess_evidence
from bankrag.reporting import MemoInput, RiskMemoGenerator
from bankrag.retrieval import RagService, build_sample_filing_store


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("question")
    args = parser.parse_args()

    plan = AgentPlanner().plan(args.question)
    rag_answer = RagService(build_sample_filing_store()).answer(args.question)
    evidence = assess_evidence(retrieval_results=rag_answer.retrieved)
    memo = RiskMemoGenerator().render_markdown(
        MemoInput(
            title="Quarterly Credit Risk Briefing",
            question=args.question,
            findings=[rag_answer.answer],
            citations=[asdict(citation) for citation in rag_answer.citations],
            confidence=evidence.confidence,
        )
    )
    print("PLAN")
    print(asdict(plan))
    print("\nANSWER")
    print(rag_answer.answer)
    print("\nMEMO")
    print(memo)


if __name__ == "__main__":
    main()
