from __future__ import annotations

from bankrag.evals.harness import RetrievalEvalCase, run_retrieval_eval
from bankrag.retrieval import build_sample_filing_store


def main() -> None:
    cases = [
        RetrievalEvalCase(
            question="What did JPMorgan say about liquidity and credit loss provisions?",
            relevant_chunk_ids={"JPM:demo:0"},
        ),
        RetrievalEvalCase(
            question="What did Bank of America say about deposit mix pressure?",
            relevant_chunk_ids={"BAC:demo:0"},
        ),
    ]
    for row in run_retrieval_eval(build_sample_filing_store(), cases):
        print(row)


if __name__ == "__main__":
    main()
