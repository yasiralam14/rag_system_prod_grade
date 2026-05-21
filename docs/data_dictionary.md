# Synthetic Banking Data Dictionary

The synthetic database is designed to look realistic enough for agent and SQL safety demos without containing real customer data.

## `branches`

Branch-level geography.

| Column | Meaning |
| --- | --- |
| `branch_id` | Synthetic branch primary key |
| `region` | Broad operating region |
| `state` | US state abbreviation |
| `city` | Branch city |

Common questions:

- Which regions hold the largest synthetic deposit balances?
- Which states have the most customers?
- How does branch exposure line up with delinquency risk?

## `customers`

Synthetic customer dimension.

| Column | Meaning |
| --- | --- |
| `customer_id` | Synthetic customer primary key |
| `synthetic_name` | Non-real generated name |
| `segment` | Retail, small business, commercial, or wealth |
| `state` | Customer state |
| `branch_id` | Home branch |
| `created_at` | Synthetic customer creation date |

Guardrail note: even though names are synthetic, demo answers should avoid exposing row-level customer identities.

## `accounts`

Deposit account records.

| Column | Meaning |
| --- | --- |
| `account_id` | Synthetic account primary key |
| `customer_id` | Owning customer |
| `account_type` | Checking, savings, money market, or CD |
| `opened_at` | Account open date |
| `balance` | Current synthetic balance |
| `status` | Active, closed, or restricted |

Portfolio use:

- deposit balance trends
- deposit mix by account type
- active versus closed account counts
- regional deposit concentration

## `loans`

Loan portfolio records.

| Column | Meaning |
| --- | --- |
| `loan_id` | Synthetic loan primary key |
| `customer_id` | Borrower |
| `loan_type` | Mortgage, auto, credit card, small business, or commercial |
| `principal` | Original principal |
| `outstanding_balance` | Current outstanding balance |
| `interest_rate` | Synthetic contractual rate |
| `origination_date` | Loan origination date |
| `maturity_date` | Loan maturity date |
| `status` | Current, watchlist, default, or paid off |

Portfolio use:

- exposure by loan type
- watchlist/default concentration
- average interest rate by product
- outstanding balance by status

## `payments`

Recent payment behavior.

| Column | Meaning |
| --- | --- |
| `payment_id` | Synthetic payment primary key |
| `loan_id` | Loan paid |
| `payment_date` | Payment date |
| `amount` | Payment amount |
| `days_late` | Days late for the payment |

Portfolio use:

- late payment frequency
- payment behavior by product
- early warning indicators for delinquencies

## `delinquencies`

Point-in-time delinquency and expected loss snapshot.

| Column | Meaning |
| --- | --- |
| `delinquency_id` | Synthetic delinquency primary key |
| `loan_id` | Related loan |
| `as_of_date` | Snapshot date |
| `days_past_due` | Current days past due |
| `delinquency_bucket` | Current, 15+, 30+, 60+, or 90+ |
| `expected_loss` | Synthetic expected loss estimate |

Portfolio use:

- expected loss by delinquency bucket
- noncurrent loan counts
- average days past due
- risk memo structured metrics

## `transactions`

Synthetic account transaction records.

| Column | Meaning |
| --- | --- |
| `transaction_id` | Synthetic transaction primary key |
| `account_id` | Related account |
| `transaction_date` | Transaction date |
| `amount` | Signed transaction amount |
| `transaction_type` | Deposit, withdrawal, card, ACH, or wire |
| `channel` | Branch, online, mobile, or ATM |

Portfolio use:

- transaction mix by channel
- net flows by transaction type
- digital versus branch activity

## `risk_scores`

Customer-level synthetic credit risk estimates.

| Column | Meaning |
| --- | --- |
| `score_id` | Synthetic score primary key |
| `customer_id` | Related customer |
| `as_of_date` | Score date |
| `credit_score` | Synthetic score |
| `default_probability` | Synthetic probability of default |
| `risk_band` | Low, medium, or high |

Portfolio use:

- risk distribution by band
- average default probability
- credit score trend fixture for demos
