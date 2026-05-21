.PHONY: install test lint format api ui seed demo eval report gh-auth

install:
	python -m pip install -e ".[rag,agent,eval,report]"

test:
	PYTHONPATH=src:. python -m unittest discover -s tests -p 'test_*.py'

lint:
	ruff check .

format:
	ruff format .

api:
	uvicorn apps.api.main:app --reload --host 0.0.0.0 --port 8000

ui:
	streamlit run apps/ui/Home.py

seed:
	python scripts/generate_synthetic_bank_data.py --rows 10000 --out data/processed/synthetic_bank.db

demo:
	python scripts/run_demo_query.py "Compare JPMorgan and Bank of America's deposit trends, credit loss provisions, and liquidity risk over the last 4 quarters."

eval:
	python scripts/run_retrieval_eval.py
	python scripts/run_answer_eval.py

report:
	python scripts/export_report.py "Compare JPMorgan and Bank of America deposit trends, liquidity risk, and credit loss provisions. Generate a memo."

gh-auth:
	python scripts/setup_github_auth.py --replace --user yasiralam14
