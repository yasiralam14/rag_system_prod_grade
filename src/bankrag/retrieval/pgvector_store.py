from __future__ import annotations

from typing import Any

from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine

from bankrag.retrieval.embeddings import HashingEmbedder
from bankrag.retrieval.vector_store import SearchResult


class PgVectorStore:
    """pgvector-backed VectorStore implementation.

    This adapter is intentionally small and explicit. It stores 384-dimensional
    vectors matching the default HashingEmbedder and can be swapped to a stronger
    embedding model if the `filing_chunks.embedding` column dimension changes.
    """

    def __init__(
        self,
        database_url: str,
        *,
        embedder: HashingEmbedder | None = None,
        index_version: str = "filing_chunks_v1",
        engine: Engine | None = None,
    ):
        self.engine = engine or create_engine(database_url)
        self.embedder = embedder or HashingEmbedder()
        self.index_version = index_version

    def upsert(self, chunks: list[dict[str, Any]]) -> None:
        statement = text(
            """
            INSERT INTO filing_chunks(
                chunk_id, company, ticker, filing_date, form, section, source_url,
                accession, text, embedding, index_version
            )
            VALUES (
                :chunk_id, :company, :ticker, NULLIF(:filing_date, '')::date,
                :form, :section, :source_url, :accession, :text,
                :embedding, :index_version
            )
            ON CONFLICT (chunk_id) DO UPDATE SET
                company = EXCLUDED.company,
                ticker = EXCLUDED.ticker,
                filing_date = EXCLUDED.filing_date,
                form = EXCLUDED.form,
                section = EXCLUDED.section,
                source_url = EXCLUDED.source_url,
                accession = EXCLUDED.accession,
                text = EXCLUDED.text,
                embedding = EXCLUDED.embedding,
                index_version = EXCLUDED.index_version
            """
        )
        rows = []
        for chunk in chunks:
            rows.append(
                {
                    **chunk,
                    "embedding": self._vector_literal(self.embedder.embed(chunk["text"])),
                    "index_version": self.index_version,
                }
            )
        with self.engine.begin() as connection:
            connection.execute(statement, rows)

    def search(
        self,
        query: str,
        *,
        top_k: int = 6,
        filters: dict[str, Any] | None = None,
    ) -> list[SearchResult]:
        where_clauses = ["index_version = :index_version"]
        params: dict[str, Any] = {
            "query_embedding": self._vector_literal(self.embedder.embed(query)),
            "top_k": top_k,
            "index_version": self.index_version,
        }
        if filters:
            for idx, (key, value) in enumerate(filters.items()):
                if key not in {"ticker", "company", "form", "section"}:
                    continue
                param_name = f"filter_{idx}"
                where_clauses.append(f"{key} = :{param_name}")
                params[param_name] = value
        statement = text(
            f"""
            SELECT
                chunk_id, company, ticker, filing_date, form, section, source_url,
                accession, text,
                1 - (embedding <=> :query_embedding) AS score
            FROM filing_chunks
            WHERE {" AND ".join(where_clauses)}
            ORDER BY embedding <=> :query_embedding
            LIMIT :top_k
            """
        )
        with self.engine.begin() as connection:
            rows = connection.execute(statement, params).mappings().all()
        results: list[SearchResult] = []
        for row in rows:
            metadata = {key: row[key] for key in row if key not in {"text", "score"}}
            results.append(
                SearchResult(
                    text=row["text"],
                    score=float(row["score"]),
                    metadata=metadata,
                )
            )
        return results

    @staticmethod
    def _vector_literal(vector: list[float]) -> str:
        return "[" + ",".join(f"{value:.8f}" for value in vector) + "]"
