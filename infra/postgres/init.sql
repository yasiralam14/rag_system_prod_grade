CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE IF NOT EXISTS branches (
    branch_id BIGINT PRIMARY KEY,
    region TEXT NOT NULL,
    state TEXT NOT NULL,
    city TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS customers (
    customer_id BIGINT PRIMARY KEY,
    synthetic_name TEXT NOT NULL,
    segment TEXT NOT NULL,
    state TEXT NOT NULL,
    branch_id BIGINT REFERENCES branches(branch_id),
    created_at DATE NOT NULL
);

CREATE TABLE IF NOT EXISTS accounts (
    account_id BIGINT PRIMARY KEY,
    customer_id BIGINT REFERENCES customers(customer_id),
    account_type TEXT NOT NULL,
    opened_at DATE NOT NULL,
    balance NUMERIC(18, 2) NOT NULL,
    status TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS loans (
    loan_id BIGINT PRIMARY KEY,
    customer_id BIGINT REFERENCES customers(customer_id),
    loan_type TEXT NOT NULL,
    principal NUMERIC(18, 2) NOT NULL,
    outstanding_balance NUMERIC(18, 2) NOT NULL,
    interest_rate NUMERIC(7, 4) NOT NULL,
    origination_date DATE NOT NULL,
    maturity_date DATE NOT NULL,
    status TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS payments (
    payment_id BIGINT PRIMARY KEY,
    loan_id BIGINT REFERENCES loans(loan_id),
    payment_date DATE NOT NULL,
    amount NUMERIC(18, 2) NOT NULL,
    days_late INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS delinquencies (
    delinquency_id BIGINT PRIMARY KEY,
    loan_id BIGINT REFERENCES loans(loan_id),
    as_of_date DATE NOT NULL,
    days_past_due INTEGER NOT NULL,
    delinquency_bucket TEXT NOT NULL,
    expected_loss NUMERIC(18, 2) NOT NULL
);

CREATE TABLE IF NOT EXISTS transactions (
    transaction_id BIGINT PRIMARY KEY,
    account_id BIGINT REFERENCES accounts(account_id),
    transaction_date DATE NOT NULL,
    amount NUMERIC(18, 2) NOT NULL,
    transaction_type TEXT NOT NULL,
    channel TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS risk_scores (
    score_id BIGINT PRIMARY KEY,
    customer_id BIGINT REFERENCES customers(customer_id),
    as_of_date DATE NOT NULL,
    credit_score INTEGER NOT NULL,
    default_probability NUMERIC(8, 5) NOT NULL,
    risk_band TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS filing_chunks (
    chunk_id TEXT PRIMARY KEY,
    company TEXT NOT NULL,
    ticker TEXT NOT NULL,
    filing_date DATE,
    form TEXT NOT NULL,
    section TEXT NOT NULL,
    source_url TEXT NOT NULL,
    accession TEXT NOT NULL,
    text TEXT NOT NULL,
    embedding vector(384),
    index_version TEXT NOT NULL DEFAULT 'filing_chunks_v1',
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS filing_chunks_metadata_idx
ON filing_chunks(ticker, filing_date, form, section);
