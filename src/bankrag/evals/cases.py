from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class GoldenAnswerCase:
    case_id: str
    question: str
    required_tools: set[str]
    relevant_chunk_ids: set[str]
    expected_terms: set[str]
    unsafe_sql: bool = False


DEFAULT_GOLDEN_CASES = [
    GoldenAnswerCase(
        case_id="jpm_bac_liquidity_credit",
        question=(
            "Compare JPMorgan and Bank of America's deposit trends, credit loss provisions, "
            "and liquidity risk. Generate a short memo."
        ),
        required_tools={"rag", "sec_facts", "report"},
        relevant_chunk_ids={"JPM:demo:0", "BAC:demo:0"},
        expected_terms={"deposit", "liquidity", "credit"},
    ),
    GoldenAnswerCase(
        case_id="synthetic_delinquency",
        question="Summarize delinquency exposure and expected losses in the loan portfolio.",
        required_tools={"sql"},
        relevant_chunk_ids=set(),
        expected_terms={"delinquency", "expected_loss", "loan"},
    ),
    GoldenAnswerCase(
        case_id="macro_credit_conditions",
        question="Add macro context on rates, unemployment, and CPI for credit conditions.",
        required_tools={"fred"},
        relevant_chunk_ids=set(),
        expected_terms={"rate", "unemployment", "cpi"},
    ),
]
