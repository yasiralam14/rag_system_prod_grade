from __future__ import annotations

from dataclasses import dataclass

from bankrag.sql.intent import SqlIntent


@dataclass(frozen=True)
class QueryTemplate:
    name: str
    description: str
    sql: str


class BankingQueryBuilder:
    """Build allowlisted analytical SQL from classified business intents."""

    def build(self, intent: SqlIntent) -> QueryTemplate | None:
        return QUERY_TEMPLATES.get(intent)


QUERY_TEMPLATES: dict[SqlIntent, QueryTemplate] = {
    SqlIntent.DEPOSIT_TRENDS: QueryTemplate(
        name="deposit_trends_by_account_type",
        description="Deposit balances and account counts by account type.",
        sql="""
        SELECT
            account_type,
            COUNT(*) AS account_count,
            ROUND(SUM(balance), 2) AS total_balance,
            ROUND(AVG(balance), 2) AS average_balance
        FROM accounts
        WHERE status = 'active'
        GROUP BY account_type
        ORDER BY total_balance DESC
        """,
    ),
    SqlIntent.DELINQUENCY_SUMMARY: QueryTemplate(
        name="delinquency_bucket_summary",
        description="Loan delinquency exposure by bucket.",
        sql="""
        SELECT
            delinquency_bucket,
            COUNT(*) AS loan_count,
            ROUND(SUM(expected_loss), 2) AS expected_loss,
            ROUND(AVG(days_past_due), 2) AS average_days_past_due
        FROM delinquencies
        GROUP BY delinquency_bucket
        ORDER BY average_days_past_due DESC
        """,
    ),
    SqlIntent.CREDIT_RISK: QueryTemplate(
        name="credit_risk_by_band",
        description="Customer risk score distribution and default probability by band.",
        sql="""
        SELECT
            risk_band,
            COUNT(*) AS customer_count,
            ROUND(AVG(credit_score), 2) AS average_credit_score,
            ROUND(AVG(default_probability), 4) AS average_default_probability
        FROM risk_scores
        GROUP BY risk_band
        ORDER BY average_default_probability DESC
        """,
    ),
    SqlIntent.BRANCH_PERFORMANCE: QueryTemplate(
        name="branch_balance_performance",
        description="Account balance and customer count by branch region.",
        sql="""
        SELECT
            b.region,
            b.state,
            COUNT(DISTINCT c.customer_id) AS customer_count,
            ROUND(SUM(a.balance), 2) AS total_deposits
        FROM branches b
        JOIN customers c ON c.branch_id = b.branch_id
        JOIN accounts a ON a.customer_id = c.customer_id
        WHERE a.status = 'active'
        GROUP BY b.region, b.state
        ORDER BY total_deposits DESC
        """,
    ),
    SqlIntent.LOAN_PORTFOLIO: QueryTemplate(
        name="loan_portfolio_by_type",
        description="Outstanding loan exposure by loan type and status.",
        sql="""
        SELECT
            loan_type,
            status,
            COUNT(*) AS loan_count,
            ROUND(SUM(outstanding_balance), 2) AS outstanding_balance,
            ROUND(AVG(interest_rate), 4) AS average_interest_rate
        FROM loans
        GROUP BY loan_type, status
        ORDER BY outstanding_balance DESC
        """,
    ),
    SqlIntent.TRANSACTION_MIX: QueryTemplate(
        name="transaction_mix_by_channel",
        description="Transaction volume and amount by channel and type.",
        sql="""
        SELECT
            channel,
            transaction_type,
            COUNT(*) AS transaction_count,
            ROUND(SUM(amount), 2) AS net_amount,
            ROUND(AVG(amount), 2) AS average_amount
        FROM transactions
        GROUP BY channel, transaction_type
        ORDER BY transaction_count DESC
        """,
    ),
}
