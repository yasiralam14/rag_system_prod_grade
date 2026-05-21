# Banking Analyst AI Copilot

Portfolio-grade AI copilot for banking analysts. It combines SEC EDGAR filing retrieval, structured financial facts, macroeconomic data, safe SQL over synthetic banking data, guardrails, evaluations, and memo generation.

## What It Answers

Example:

> Compare JPMorgan and Bank of America's deposit trends, credit loss provisions, and liquidity risk over the last 4 quarters. Cite filings, query structured financial metrics, and generate a short risk memo.

## Architecture

```mermaid
flowchart LR
  U[Analyst / UI] --> API[FastAPI Service]
  API --> Planner[Agentic Planner]
  Planner --> RAG[Financial Filing RAG]
  Planner --> SQL[Safe SQL Agent]
  Planner --> SEC[SEC Facts API]
  Planner --> FRED[FRED Macro API]
  Planner --> Report[Memo Generator]
  RAG --> Vector[(pgvector / local vector index)]
  SQL --> PG[(PostgreSQL synthetic banking DB)]
  SEC --> Edgar[SEC EDGAR JSON APIs]
  FRED --> Fed[FRED API]
  API --> Eval[Evaluation + Observability]
```

## Project Structure

```text
apps/
  api/                  FastAPI app and HTTP contracts
  ui/                   Streamlit demo app
src/bankrag/
  agents/               Planner/router and tool orchestration
  config/               Environment-driven settings
  data/                 Static metadata and seed constants
  evals/                Retrieval, SQL, faithfulness, latency metrics
  fred/                 FRED macro client
  guardrails/           Citation, evidence, PII, confidence checks
  ingestion/            SEC filing download, parsing, chunking, indexing
  llm/                  OpenRouter-compatible model client
  observability/        Structured logging and run tracing
  reporting/            Markdown risk memo generation
  retrieval/            Embeddings, vector store interfaces, search
  sec/                  SEC submissions/companyfacts clients
  sql/                  Synthetic schema, safe SQL validation/execution
infra/
  postgres/             Database init SQL
  k8s/                  Optional deployment manifests
scripts/                Reproducible CLI workflows
tests/                  Unit and integration tests
docs/                   Design docs and benchmark notes
```

## Quick Start

1. Create environment:

```bash
cp .env.example .env
# Fill OPENROUTER_API_KEY and SEC_USER_AGENT in .env
```

2. Install dependencies:

```bash
python -m venv .venv
source .venv/bin/activate
make install
```

3. Start infrastructure:

```bash
docker compose up -d postgres
```

4. Generate synthetic banking data:

```bash
make seed
```

5. Run API and UI:

```bash
make api
make ui
```

## Current Defaults

- LLM provider: OpenRouter-compatible chat completions
- Default model: `deepseek/deepseek-v4-flash:free`
- Vector path: local deterministic embeddings for tests, pgvector-ready interfaces for deployment
- Data scope: JPM, BAC, WFC, C, GS seed companies
- Reports: Markdown risk memo first, PDF/PPT hooks later

## Production-Grade Behaviors

- repeatable ingestion with chunk metadata and index versioning
- section-aware filing chunks for Risk Factors, MD&A, Liquidity, and Credit Losses
- citation-backed RAG answers
- safe SQL validation with table allowlist, read-only enforcement, and row limits
- SQL intent classification and template-based metric generation
- SEC company facts trend normalization for deposits, allowances, provisions, assets, and debt
- FRED macro context summaries for rates, unemployment, and CPI
- hybrid retrieval and reranking with section boosts
- guardrails for missing evidence, unsupported claims, synthetic PII masking, and confidence scoring
- numeric claim validation against SQL/API evidence
- eval harness for Recall@K, MRR, NDCG, latency, hallucination markers, and SQL accuracy
- structured logs with prompt/model/index versions and failure categories

## Useful Commands

```bash
make seed      # generate local synthetic SQLite banking database
make demo      # run a no-server demo query
make eval      # run retrieval and answer-quality evals
make report    # export a markdown risk memo into data/reports/
make test      # run the test suite
make lint      # run ruff
```

## API Examples

Plan a question:

```bash
curl -X POST http://127.0.0.1:8000/plan \
  -H 'Content-Type: application/json' \
  -d '{"question":"Compare JPMorgan liquidity and summarize delinquency exposure."}'
```

Run a full analysis:

```bash
curl -X POST http://127.0.0.1:8000/ask \
  -H 'Content-Type: application/json' \
  -d '{
    "question": "Compare JPMorgan liquidity and summarize delinquency exposure.",
    "generate_report": true,
    "sql_database_path": "data/processed/synthetic_bank.db"
  }'
```

Set `"use_external_data": true` to call SEC/FRED live APIs. Keep it false for fast offline demos.
