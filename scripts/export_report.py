from __future__ import annotations

import argparse
from pathlib import Path

from bankrag.agents import AnalystOrchestrator
from bankrag.config import get_settings
from bankrag.retrieval import RagService, build_sample_filing_store


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("question")
    parser.add_argument("--out", type=Path, default=Path("data/reports/risk_memo.md"))
    args = parser.parse_args()

    orchestrator = AnalystOrchestrator(
        settings=get_settings(),
        rag_service=RagService(build_sample_filing_store()),
    )
    response = orchestrator.run(args.question, generate_report=True)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(response.report_markdown or response.answer, encoding="utf-8")
    print(f"wrote {args.out}")


if __name__ == "__main__":
    main()
