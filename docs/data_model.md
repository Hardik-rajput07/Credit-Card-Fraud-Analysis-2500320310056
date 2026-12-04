# Data Model

## Star schema
There is one main (fact) table in the middle and 3 detail (dimension)
tables around it. The SQL is in sql/schema.sql
(SQLite) and sql/schema_oracle.sql (Oracle).

| Table | Type | One row is | Primary key |
|---|---|---|---|
| fact_transaction | fact | one payment | transaction_id |
| dim_card | dimension | one card | card_id |
| dim_merchant | dimension | one shop | merchant_id |
| dim_date | dimension | one day | date_key |

dim_date is not in the CSV files. src/load_and_query.py makes it from
transaction_time when it loads the data.

## Keys and checks
- Primary key: no two rows can have the same ID.
- Foreign key: a payment must use a card, shop and date that exist.
- CHECK: stops wrong values, like an amount of 0 or less.

## What changes for Oracle
| SQLite | Oracle |
|---|---|
| PRAGMA foreign_keys = ON | Not needed |
| TEXT | VARCHAR2 with a size, like VARCHAR2(16) for card_id |
| INTEGER | NUMBER, like NUMBER(8) for date_key |
| REAL | NUMBER(12,2) for amount and credit_limit |
| Dates saved as TEXT | DATE, and TIMESTAMP for transaction_time |

## ER diagram (for draw.io)
Draw 4 boxes. Put fact_transaction in the middle.
PK means primary key and FK means foreign key.

**fact_transaction**
transaction_id (PK), card_id (FK), merchant_id (FK), date_key (FK),
transaction_time, hour, amount, channel, city, is_fraud, flag_high_amount, flag_odd_hour,
flag_velocity

**dim_card** (left)
card_id (PK), card_type, home_city, credit_limit, issue_date

**dim_merchant** (right)
merchant_id (PK), merchant_name, merchant_category, city

**dim_date** (top)
date_key (PK), full_date, month, year, weekday

Draw 3 lines. Each one is one-to-many:
- dim_card to fact_transaction: one card has many payments
- dim_merchant to fact_transaction: one shop has many payments
- dim_date to fact_transaction: one day has many payments

Put "1" at the dimension end and "many" (crow's foot) at the fact end.
