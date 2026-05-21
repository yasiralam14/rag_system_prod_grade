# Architecture Notes

## Design Goals

- keep ingestion repeatable and versioned
- use metadata-aware retrieval with citations
- separate filing RAG from structured SQL and external API facts
- validate generated SQL before execution
- expose public planner traces without hidden chain-of-thought
- measure retrieval quality, SQL accuracy, hallucination risk, latency, and cost

## Main Runtime Flow

1. FastAPI receives an analyst question.
2. Planner selects tools: filing RAG, safe SQL, SEC facts, FRED macro data, and/or report generation.
3. Retrieval searches filing chunks with metadata and returns citations.
4. SQL validator enforces read-only SELECT/WITH, table allowlist, single statement, and row limits.
5. Guardrails check evidence availability, citations, PII masking, and confidence.
6. Reporter generates a Markdown risk memo with citations and structured metrics.

## Extension Points

- Replace `HashingEmbedder` with `sentence-transformers` or an embedding API.
- Replace `InMemoryVectorStore` with pgvector-backed storage.
- Add LangGraph nodes around the planner and tool calls.
- Add PDF/PPT export after Markdown memo output is stable.

## Evidence Contracts

The system keeps evidence in separate channels so each claim can be audited:

- filing RAG returns text snippets, scores, chunk IDs, filing dates, sections, and source URLs
- SQL returns validated SQL, execution latency, rows, and row counts
- SEC facts return tag-level trends with latest value, previous value, delta, and percent change
- FRED returns latest macro observations and prior-observation deltas
- report generation receives normalized findings plus the raw citation list

This structure keeps answer generation from becoming a black box. A reviewer can inspect whether a memo sentence came from a filing chunk, a validated SQL row, a structured SEC fact, or macro context.

## Planner Policy

The planner is rule-first by design. For a portfolio project, deterministic routing is easier to test and easier to explain than sending every question to a model router. The planner can later become a LangGraph node or model-backed classifier, but the public contract should stay the same:

- selected tool name
- public reason
- high-level trace entry
- report requirement flag

The trace is intentionally not chain-of-thought. It gives operational transparency without exposing private reasoning.

## Local Demo Mode

The local demo mode uses sample filing chunks and a generated SQLite database. This lets the API, UI, tests, evals, and memo generation run without SEC/FRED/network access. Live external APIs are opt-in through `use_external_data`.
