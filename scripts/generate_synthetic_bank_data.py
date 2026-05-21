from __future__ import annotations

import argparse
import random
import sqlite3
from datetime import date, timedelta
from pathlib import Path

from bankrag.sql.schema import SCHEMA_SQL

SEGMENTS = ["retail", "small_business", "commercial", "wealth"]
ACCOUNT_TYPES = ["checking", "savings", "money_market", "cd"]
LOAN_TYPES = ["mortgage", "auto", "credit_card", "small_business", "commercial"]
REGIONS = [
    ("Northeast", "NY", "New York"),
    ("Mid-Atlantic", "NC", "Charlotte"),
    ("South", "TX", "Dallas"),
    ("West", "CA", "San Francisco"),
    ("Midwest", "IL", "Chicago"),
]


def generate(out: Path, rows: int, seed: int = 7) -> None:
    random.seed(seed)
    out.parent.mkdir(parents=True, exist_ok=True)
    if out.exists():
        out.unlink()
    with sqlite3.connect(out) as connection:
        connection.executescript(SCHEMA_SQL)
        _insert_branches(connection)
        customer_count = max(100, rows // 5)
        _insert_customers(connection, customer_count)
        _insert_accounts(connection, rows)
        loan_count = max(100, rows // 3)
        _insert_loans(connection, loan_count, customer_count)
        _insert_payments(connection, loan_count)
        _insert_delinquencies(connection, loan_count)
        _insert_transactions(connection, rows)
        _insert_risk_scores(connection, customer_count)


def _insert_branches(connection: sqlite3.Connection) -> None:
    connection.executemany(
        "INSERT INTO branches(branch_id, region, state, city) VALUES (?, ?, ?, ?)",
        [(idx + 1, *row) for idx, row in enumerate(REGIONS)],
    )


def _insert_customers(connection: sqlite3.Connection, count: int) -> None:
    today = date.today()
    rows = []
    for customer_id in range(1, count + 1):
        rows.append(
            (
                customer_id,
                f"Synthetic Customer {customer_id}",
                random.choice(SEGMENTS),
                random.choice(REGIONS)[1],
                random.randint(1, len(REGIONS)),
                (today - timedelta(days=random.randint(30, 3000))).isoformat(),
            )
        )
    connection.executemany(
        """
        INSERT INTO customers(customer_id, synthetic_name, segment, state, branch_id, created_at)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        rows,
    )


def _insert_accounts(connection: sqlite3.Connection, count: int) -> None:
    customer_count = connection.execute("SELECT COUNT(*) FROM customers").fetchone()[0]
    rows = []
    for account_id in range(1, count + 1):
        balance = max(0.0, random.gauss(18_000, 23_000))
        rows.append(
            (
                account_id,
                random.randint(1, customer_count),
                random.choice(ACCOUNT_TYPES),
                (date.today() - timedelta(days=random.randint(1, 2500))).isoformat(),
                round(balance, 2),
                random.choices(["active", "closed", "restricted"], [0.92, 0.06, 0.02])[0],
            )
        )
    connection.executemany(
        """
        INSERT INTO accounts(account_id, customer_id, account_type, opened_at, balance, status)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        rows,
    )


def _insert_loans(connection: sqlite3.Connection, count: int, customer_count: int) -> None:
    rows = []
    for loan_id in range(1, count + 1):
        principal = random.uniform(5_000, 750_000)
        outstanding = principal * random.uniform(0.05, 1.0)
        originated = date.today() - timedelta(days=random.randint(120, 3000))
        rows.append(
            (
                loan_id,
                random.randint(1, customer_count),
                random.choice(LOAN_TYPES),
                round(principal, 2),
                round(outstanding, 2),
                round(random.uniform(0.035, 0.149), 4),
                originated.isoformat(),
                (originated + timedelta(days=random.randint(365, 9000))).isoformat(),
                random.choices(
                    ["current", "watchlist", "default", "paid_off"],
                    [0.78, 0.12, 0.03, 0.07],
                )[0],
            )
        )
    connection.executemany(
        """
        INSERT INTO loans(
          loan_id, customer_id, loan_type, principal, outstanding_balance, interest_rate,
          origination_date, maturity_date, status
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        rows,
    )


def _insert_payments(connection: sqlite3.Connection, loan_count: int) -> None:
    rows = []
    payment_id = 1
    for loan_id in range(1, loan_count + 1):
        for month in range(1, 5):
            days_late = random.choices([0, 5, 15, 35, 65], [0.75, 0.1, 0.08, 0.05, 0.02])[0]
            rows.append(
                (
                    payment_id,
                    loan_id,
                    (date.today() - timedelta(days=30 * month)).isoformat(),
                    round(random.uniform(100, 5500), 2),
                    days_late,
                )
            )
            payment_id += 1
    connection.executemany(
        """
        INSERT INTO payments(payment_id, loan_id, payment_date, amount, days_late)
        VALUES (?, ?, ?, ?, ?)
        """,
        rows,
    )


def _insert_delinquencies(connection: sqlite3.Connection, loan_count: int) -> None:
    rows = []
    for delinquency_id, loan_id in enumerate(range(1, loan_count + 1), start=1):
        dpd = random.choices([0, 15, 30, 60, 90], [0.78, 0.08, 0.07, 0.05, 0.02])[0]
        bucket = "current" if dpd == 0 else f"{dpd}+"
        rows.append(
            (
                delinquency_id,
                loan_id,
                date.today().isoformat(),
                dpd,
                bucket,
                round(random.uniform(0, 25_000) * (1 + dpd / 30), 2),
            )
        )
    connection.executemany(
        """
        INSERT INTO delinquencies(
          delinquency_id, loan_id, as_of_date, days_past_due, delinquency_bucket, expected_loss
        )
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        rows,
    )


def _insert_transactions(connection: sqlite3.Connection, count: int) -> None:
    rows = []
    account_count = connection.execute("SELECT COUNT(*) FROM accounts").fetchone()[0]
    for transaction_id in range(1, count + 1):
        rows.append(
            (
                transaction_id,
                random.randint(1, account_count),
                (date.today() - timedelta(days=random.randint(1, 365))).isoformat(),
                round(random.gauss(0, 850), 2),
                random.choice(["deposit", "withdrawal", "card", "ach", "wire"]),
                random.choice(["branch", "online", "mobile", "atm"]),
            )
        )
    connection.executemany(
        """
        INSERT INTO transactions(
          transaction_id, account_id, transaction_date, amount, transaction_type, channel
        )
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        rows,
    )


def _insert_risk_scores(connection: sqlite3.Connection, customer_count: int) -> None:
    rows = []
    for score_id, customer_id in enumerate(range(1, customer_count + 1), start=1):
        score = int(random.gauss(690, 75))
        score = min(850, max(300, score))
        pd = max(0.001, min(0.35, (720 - score) / 1000 + random.uniform(0, 0.03)))
        band = "low" if pd < 0.04 else "medium" if pd < 0.1 else "high"
        rows.append((score_id, customer_id, date.today().isoformat(), score, round(pd, 4), band))
    connection.executemany(
        """
        INSERT INTO risk_scores(
          score_id, customer_id, as_of_date, credit_score, default_probability, risk_band
        )
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        rows,
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--rows", type=int, default=10000)
    parser.add_argument("--out", type=Path, default=Path("data/processed/synthetic_bank.db"))
    args = parser.parse_args()
    generate(args.out, args.rows)
    print(f"wrote {args.out}")


if __name__ == "__main__":
    main()
