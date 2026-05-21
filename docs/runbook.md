# Local Runbook

This runbook is for demos, portfolio recordings, and quick debugging.

## First-Time Setup

```bash
python -m venv .venv
source .venv/bin/activate
make install
cp .env.example .env
```

Fill in `.env` locally:

- `OPENROUTER_API_KEY` for live generation
- `OPENROUTER_MODEL=deepseek/deepseek-v4-flash:free`
- `SEC_USER_AGENT` with your app/contact identity
- `FRED_API_KEY` only if live macro data is needed

## Fast Offline Demo

```bash
make seed
make api
make ui
```

Open:

- API docs: `http://127.0.0.1:8000/docs`
- Streamlit UI: `http://127.0.0.1:8501`

Keep `use_external_data` false for the fastest demo. This mode uses sample filing chunks and the generated synthetic database.

## Live External Data Demo

Before enabling live data:

- set a real SEC user agent
- optionally set `FRED_API_KEY`
- expect slower requests because SEC and FRED calls are network-bound

Request body:

```json
{
  "question": "Compare JPMorgan and Bank of America deposit trends, provisions, and liquidity risk.",
  "generate_report": true,
  "use_external_data": true
}
```

## Common Checks

Run all tests:

```bash
make test
```

Run lint:

```bash
make lint
```

Generate synthetic data:

```bash
python scripts/generate_synthetic_bank_data.py --rows 10000 --out data/processed/synthetic_bank.db
```

Run evals:

```bash
make eval
```

Export a memo:

```bash
make report
```

## Troubleshooting

### API starts but SQL evidence is missing

Run `make seed`. The API expects `data/processed/synthetic_bank.db` by default.

### Filing claims have citation guardrail failures

Check that the answer contains bracket citations like `[1]` and that the RAG service returned citation metadata.

### SEC API fails

Confirm `SEC_USER_AGENT` is set to a clear app/contact string. SEC may throttle anonymous or overly aggressive clients.

### FRED API returns sample data

That is expected when `FRED_API_KEY` is empty. The client falls back to sample macro observations for local demos.

### Streamlit asks for an email

Press Enter with a blank value. This is Streamlit's first-run prompt.

## Demo Script

Use this flow for a concise portfolio walkthrough:

1. Show the architecture diagram in `README.md`.
2. Run `make seed` to prove reproducible data generation.
3. Run `make test` to show guardrails and SQL validation are covered.
4. Open `/docs` and submit a complex `/ask` query.
5. Point out the public planner trace.
6. Show citations and guardrail results.
7. Show the generated risk memo.
8. Run `make eval` and show retrieval/answer metrics.

## What To Build Next

Best follow-up improvements:

- persistent pgvector ingestion instead of in-memory sample chunks
- a small React dashboard if you want a polished frontend
- Alembic migrations for Postgres schema management
- OpenTelemetry traces
- PDF/PPT export from the Markdown memo
- a richer labeled SEC filing eval set

## GitHub CLI Auth Without Browser Login

This cannot bypass GitHub MFA, SSO, token expiration, or organization authorization rules. It does avoid the `gh` browser/device-code flow by authenticating from a token.

Create a GitHub token, then run:

```bash
source .venv/bin/activate
python scripts/setup_github_auth.py --replace --user yasiralam14
```

The script prompts for the token without echoing it. You can also use an environment variable:

```bash
GITHUB_TOKEN=YOUR_TOKEN python scripts/setup_github_auth.py --replace --user yasiralam14
```

Recommended classic token scopes for broad `gh` use:

- `repo`
- `read:org`
- `gist`
- `workflow` if you need to trigger or edit GitHub Actions workflows

For fine-grained tokens, authorize the specific repositories and permissions you need. If an organization enforces SSO, authorize the token for that org in GitHub settings.
