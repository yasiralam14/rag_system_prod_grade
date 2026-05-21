# Production Readiness Checklist

This project is intentionally small enough to run on a laptop, but the structure mirrors systems that can be hardened for production.

## Data Ingestion

- SEC clients use the official JSON endpoints for submissions and company facts.
- Filing ingestion keeps ticker, company, accession, form, filing date, section, and source URL metadata on every chunk.
- Chunk IDs are deterministic for a company/accession/window combination.
- The vector index has an explicit version name so re-indexing can be tracked.
- Raw, processed, and report data directories are separated.

Recommended next hardening:

- persist raw filing HTML before parsing so ingestion is replayable without a second SEC request
- add a manifest table with document checksum, parser version, chunker version, embedding model, and index version
- add backoff and retry policies for SEC/FRED requests
- add an ingestion lock so two jobs cannot write the same index version concurrently

## Retrieval

- Retrieval supports metadata filtering and section-aware reranking.
- Results carry citation metadata all the way to the answer contract.
- The RAG service refuses when no filing evidence is available.
- The eval harness measures Recall@K, MRR, and NDCG.

Recommended next hardening:

- add sparse BM25 retrieval alongside vector search
- add a cross-encoder reranker for the final 20 candidates
- evaluate by filing section so Risk Factors, MD&A, Liquidity, and Credit Losses can be tuned separately
- track retrieval drift when embedding model or chunking rules change

## SQL Safety

- The SQL validator allows only a single SELECT/WITH statement.
- Mutating keywords are denied.
- Tables must be in an allowlist.
- Row limits are injected when missing.
- The SQL agent uses templates from classified intents instead of free-form execution.

Recommended next hardening:

- parse SQL with a full SQL parser before execution
- add column-level allowlists for sensitive synthetic PII fields
- run SQL with a read-only database user
- add timeout and statement-cost limits in Postgres

## Guardrails

- Filing claims require citations.
- Evidence availability drives confidence.
- Synthetic PII is masked.
- Numeric claims can be checked against structured evidence rows.
- The response includes a public trace without hidden chain-of-thought.

Recommended next hardening:

- add contradiction checks between filing RAG and structured facts
- add claim-level attribution rather than answer-level citation status
- store guardrail failures as structured categories for dashboarding
- add manual review queues for low-confidence or high-impact answers

## Observability

- Run traces capture planner tools, retrieval counts, report generation, model, and index version.
- Cost estimation is model-aware and can be expanded with current provider pricing.
- Logs are JSON-formatted for ingestion into standard monitoring stacks.

Recommended next hardening:

- send traces to OpenTelemetry
- log prompt version, chunker version, SQL template version, and model version on every request
- build latency histograms by tool and endpoint
- add dashboards for failure rates, unsupported-answer refusals, and citation failures

## Deployment

- Docker Compose provisions Postgres with pgvector.
- The API and UI are separate services.
- A Kubernetes starter manifest is included for the API.

Recommended next hardening:

- split secrets into a proper secret manager
- add readiness checks for database connectivity and vector index availability
- build immutable Docker images in CI
- run migrations with Alembic instead of direct init SQL for long-lived deployments
