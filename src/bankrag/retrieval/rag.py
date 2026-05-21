from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

from bankrag.guardrails.citations import validate_citations
from bankrag.retrieval.vector_store import SearchResult, VectorStore


class ChatModel(Protocol):
    def complete(self, messages: list[dict[str, str]], *, temperature: float = 0.1) -> str: ...


@dataclass(frozen=True)
class Citation:
    company: str
    filing_date: str
    section: str
    source_url: str
    chunk_id: str


@dataclass(frozen=True)
class RagAnswer:
    answer: str
    citations: list[Citation]
    retrieved: list[SearchResult]
    citation_check: dict[str, object]


class RagService:
    def __init__(self, vector_store: VectorStore, model: ChatModel | None = None):
        self.vector_store = vector_store
        self.model = model

    def answer(self, question: str, *, top_k: int = 6) -> RagAnswer:
        results = self.vector_store.search(question, top_k=top_k)
        citations = [
            Citation(
                company=str(item.metadata.get("company", "")),
                filing_date=str(item.metadata.get("filing_date", "")),
                section=str(item.metadata.get("section", "")),
                source_url=str(item.metadata.get("source_url", "")),
                chunk_id=str(item.metadata.get("chunk_id", "")),
            )
            for item in results
        ]
        if not results:
            return RagAnswer(
                answer="I do not have enough filing evidence to answer this question.",
                citations=[],
                retrieved=[],
                citation_check={"passed": False, "reason": "no_retrieval_results"},
            )

        context = "\n\n".join(
            f"[{idx + 1}] {result.metadata.get('company')} "
            f"{result.metadata.get('form')} {result.metadata.get('filing_date')} "
            f"{result.metadata.get('section')}\n{result.text}"
            for idx, result in enumerate(results)
        )
        if self.model is None:
            answer = self._extractive_answer(question, results)
        else:
            answer = self.model.complete(
                [
                    {
                        "role": "system",
                        "content": (
                            "You are a banking analyst copilot. Answer only from provided filing "
                            "context. Include bracket citations like [1] for every filing claim. "
                            "If evidence is insufficient, say so."
                        ),
                    },
                    {
                        "role": "user",
                        "content": f"Question: {question}\n\nFiling context:\n{context}",
                    },
                ]
            )
        return RagAnswer(
            answer=answer,
            citations=citations,
            retrieved=results,
            citation_check=validate_citations(answer, citations),
        )

    @staticmethod
    def _extractive_answer(question: str, results: list[SearchResult]) -> str:
        lines = [f"Question: {question}", "Relevant filing evidence:"]
        for idx, result in enumerate(results[:4], start=1):
            snippet = result.text[:420].strip()
            lines.append(
                f"[{idx}] {result.metadata.get('company')} "
                f"{result.metadata.get('filing_date')} "
                f"{result.metadata.get('section')}: {snippet}"
            )
        return "\n".join(lines)
