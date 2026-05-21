# API Contracts

## `GET /health`

Returns service status and configured model.

Response:

```json
{
  "status": "ok",
  "model": "deepseek/deepseek-v4-flash:free"
}
```

## `POST /plan`

Plans a question into public tool-routing decisions.

Request:

```json
{
  "question": "Compare JPMorgan liquidity and summarize delinquency exposure."
}
```

Response fields:

- `query`: original question
- `tools`: selected tool names and public reasons
- `reasoning_trace`: concise explainable routing trace
- `requires_report`: whether report generation was requested

## `POST /ask`

Runs the full analyst workflow.

Request:

```json
{
  "question": "Compare JPMorgan liquidity and summarize delinquency exposure.",
  "generate_report": true,
  "use_external_data": false,
  "sql_database_path": "data/processed/synthetic_bank.db"
}
```

Response fields:

- `answer`: analyst-facing answer
- `plan`: public routing plan
- `evidence.sql`: SQL intent, validated SQL, rows, and execution metadata
- `evidence.sec_facts`: SEC company fact trends when external data is enabled
- `evidence.macro`: FRED macro summaries when external data is enabled
- `evidence.findings`: normalized evidence statements used to write the answer
- `evidence.errors`: tool-level failures that should be shown as limitations
- `citations`: filing citation metadata
- `confidence`: evidence-driven confidence score
- `guardrails`: citation, evidence, and numeric-claim validation results
- `trace`: structured event trace with elapsed time
- `cost`: token and cost estimate
- `report_markdown`: generated memo when requested

## Error Philosophy

The API should prefer partial, explicitly limited answers over silent failures.

Examples:

- If SQL data is missing, return RAG findings and include a SQL error in `evidence.errors`.
- If SEC/FRED is disabled, do not block the answer; just omit those evidence fields.
- If citations are missing for filing claims, surface the failed citation guardrail.
- If evidence is missing entirely, return a refusal-style answer with low confidence.

## Versioning

The current API is pre-1.0 and optimized for portfolio demonstration. Production versioning should include:

- endpoint version prefix such as `/v1/ask`
- prompt IDs in traces
- index version in traces
- SQL template version in SQL payloads
- schema version for every response envelope
