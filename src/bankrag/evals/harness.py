from __future__ import annotations

from dataclasses import dataclass

from bankrag.evals.metrics import mean_reciprocal_rank, ndcg_at_k, recall_at_k
from bankrag.retrieval.vector_store import VectorStore


@dataclass(frozen=True)
class RetrievalEvalCase:
    question: str
    relevant_chunk_ids: set[str]


def run_retrieval_eval(
    vector_store: VectorStore, cases: list[RetrievalEvalCase], top_k: int = 5
) -> list[dict[str, float | str]]:
    rows: list[dict[str, float | str]] = []
    for case in cases:
        results = vector_store.search(case.question, top_k=top_k)
        ranked_ids = [str(result.metadata.get("chunk_id", "")) for result in results]
        rows.append(
            {
                "question": case.question,
                "recall_at_k": recall_at_k(ranked_ids, case.relevant_chunk_ids, top_k),
                "mrr": mean_reciprocal_rank(ranked_ids, case.relevant_chunk_ids),
                "ndcg_at_k": ndcg_at_k(ranked_ids, case.relevant_chunk_ids, top_k),
            }
        )
    return rows
