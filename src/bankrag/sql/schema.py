ALLOWED_TABLES = {
    "customers",
    "branches",
    "accounts",
    "loans",
    "payments",
    "delinquencies",
    "transactions",
    "risk_scores",
}

SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS branches (
    branch_id INTEGER PRIMARY KEY,
    region TEXT NOT NULL,
    state TEXT NOT NULL,
    city TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS customers (
    customer_id INTEGER PRIMARY KEY,
    synthetic_name TEXT NOT NULL,
    segment TEXT NOT NULL,
    state TEXT NOT NULL,
    branch_id INTEGER NOT NULL,
    created_at TEXT NOT NULL,
    FOREIGN KEY (branch_id) REFERENCES branches(branch_id)
);

CREATE TABLE IF NOT EXISTS accounts (
    account_id INTEGER PRIMARY KEY,
    customer_id INTEGER NOT NULL,
    account_type TEXT NOT NULL,
    opened_at TEXT NOT NULL,
    balance REAL NOT NULL,
    status TEXT NOT NULL,
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
);

CREATE TABLE IF NOT EXISTS loans (
    loan_id INTEGER PRIMARY KEY,
    customer_id INTEGER NOT NULL,
    loan_type TEXT NOT NULL,
    principal REAL NOT NULL,
    outstanding_balance REAL NOT NULL,
    interest_rate REAL NOT NULL,
    origination_date TEXT NOT NULL,
    maturity_date TEXT NOT NULL,
    status TEXT NOT NULL,
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
);

CREATE TABLE IF NOT EXISTS payments (
    payment_id INTEGER PRIMARY KEY,
    loan_id INTEGER NOT NULL,
    payment_date TEXT NOT NULL,
    amount REAL NOT NULL,
    days_late INTEGER NOT NULL,
    FOREIGN KEY (loan_id) REFERENCES loans(loan_id)
);

CREATE TABLE IF NOT EXISTS delinquencies (
    delinquency_id INTEGER PRIMARY KEY,
    loan_id INTEGER NOT NULL,
    as_of_date TEXT NOT NULL,
    days_past_due INTEGER NOT NULL,
    delinquency_bucket TEXT NOT NULL,
    expected_loss REAL NOT NULL,
    FOREIGN KEY (loan_id) REFERENCES loans(loan_id)
);

CREATE TABLE IF NOT EXISTS transactions (
    transaction_id INTEGER PRIMARY KEY,
    account_id INTEGER NOT NULL,
    transaction_date TEXT NOT NULL,
    amount REAL NOT NULL,
    transaction_type TEXT NOT NULL,
    channel TEXT NOT NULL,
    FOREIGN KEY (account_id) REFERENCES accounts(account_id)
);

CREATE TABLE IF NOT EXISTS risk_scores (
    score_id INTEGER PRIMARY KEY,
    customer_id INTEGER NOT NULL,
    as_of_date TEXT NOT NULL,
    credit_score INTEGER NOT NULL,
    default_probability REAL NOT NULL,
    risk_band TEXT NOT NULL,
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
);
"""
