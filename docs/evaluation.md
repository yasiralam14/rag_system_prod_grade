# Evaluation Plan

## Retrieval

- Recall@K over labeled filing chunks
- MRR over first relevant chunk
- NDCG@K for ranked relevance
- citation coverage and source URL completeness

## SQL

- validation pass/fail rate
- unsafe query rejection tests
- execution accuracy against known synthetic fixtures
- row-limit enforcement

## Answer Quality

- filing claim citation rate
- unsupported claim rate
- numeric consistency against SQL/API outputs
- refusal correctness when evidence is missing

## Observability

- latency by stage
- model and prompt version
- index version
- failure category
- estimated token cost per request

## Golden Case Lifecycle

Golden cases should be small, inspectable, and tied to source evidence. A good case includes:

- the user question
- required tools
- relevant chunk IDs
- expected answer terms
- expected SQL template or intent when structured data is required
- whether the correct behavior is refusal

When chunking, embeddings, prompts, or SQL templates change, run the golden suite before and after the change. The benchmark record should note:

- code commit
- index version
- embedding model
- reranker configuration
- model name
- average latency
- average cost
- failed guardrail categories

## Suggested Portfolio Metrics Table

| Metric | Target |
| --- | --- |
| Retrieval Recall@5 | >= 0.85 on labeled filing chunks |
| MRR | >= 0.70 on labeled filing chunks |
| Citation coverage | 100% for filing claims |
| Unsafe SQL rejection | 100% on mutation/drop/unknown-table tests |
| SQL execution accuracy | >= 0.90 on templated synthetic questions |
| Unsupported-answer refusal | >= 0.90 on no-evidence questions |
| p95 latency | < 8 seconds for local demo mode |
| Cost per query | visible in every response |

## Failure Categories

Track failures with stable category names:

- `retrieval_miss`
- `citation_missing`
- `numeric_mismatch`
- `unsafe_sql_rejected`
- `sql_no_intent`
- `external_api_unavailable`
- `low_confidence`
- `report_generation_failed`

Stable categories make the project look more operationally mature than a notebook-only demo.
