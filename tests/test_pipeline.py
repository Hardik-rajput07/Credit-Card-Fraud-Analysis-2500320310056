# Checks the cleaned data and database. Run from the project folder:
#   python tests/test_pipeline.py
# Run src/load_and_query.py first, so that data/fraud.db is up to date.
import os
import sqlite3

import pandas as pd

cards = pd.read_csv("data/clean/cards_clean.csv")
merchants = pd.read_csv("data/clean/merchants_clean.csv")
tx = pd.read_csv("data/clean/transactions_clean.csv")

if not os.path.exists("data/fraud.db"):
    raise SystemExit("data/fraud.db not found. Run: python src/load_and_query.py")
con = sqlite3.connect("data/fraud.db")

results = []


def check(name, passed, detail=""):
    status = "PASS" if passed else "FAIL"
    results.append({"test": name, "result": status, "detail": detail})
    print(f"{status}  {name}  {detail}")


# 1. No duplicate keys
for label, table, key in [("cards", cards, "card_id"), ("merchants", merchants, "merchant_id"),
                          ("transactions", tx, "transaction_id")]:
    n = int(table[key].duplicated().sum())
    check(f"No duplicate {key} in {label}", n == 0, f"duplicates={n}")

# 2. No missing required fields
for label, table in [("cards", cards), ("merchants", merchants), ("transactions", tx)]:
    n = int(table.isna().sum().sum())
    check(f"No missing values in {label}", n == 0, f"missing={n}")

# 3. Valid value ranges
check("amount is more than 0", bool((tx["amount"] > 0).all()))
check("hour is 0 to 23", bool(tx["hour"].between(0, 23).all()))
check("is_fraud is 0 or 1", bool(tx["is_fraud"].isin([0, 1]).all()))
check("channel is Online, POS or Unknown", bool(tx["channel"].isin(["Online", "POS", "Unknown"]).all()))
check("credit_limit is more than 0", bool((cards["credit_limit"] > 0).all()))

# 4. Python total equals SQL total
rows, amount, fraud = con.execute(
    "SELECT COUNT(*), SUM(amount), SUM(is_fraud) FROM fact_transaction").fetchone()
check("Row count: Python equals SQL", rows == len(tx), f"python={len(tx)} sql={rows}")
check("Total amount: Python equals SQL", abs(amount - tx["amount"].sum()) < 0.01,
      f"python={tx['amount'].sum():.2f} sql={amount:.2f}")
check("Fraud count: Python equals SQL", fraud == tx["is_fraud"].sum(), f"python={tx['is_fraud'].sum()} sql={fraud}")

# 5. Every fact row has a matching dimension row
for dim, key in [("dim_card", "card_id"), ("dim_merchant", "merchant_id"), ("dim_date", "date_key")]:
    n = con.execute(f"SELECT COUNT(*) FROM fact_transaction f LEFT JOIN {dim} d ON f.{key} = d.{key} "
                    f"WHERE d.{key} IS NULL").fetchone()[0]
    check(f"Every payment has a row in {dim}", n == 0, f"unmatched={n}")

con.close()
os.makedirs("reports", exist_ok=True)
pd.DataFrame(results).to_csv("reports/test_results.csv", index=False)
failed = sum(r["result"] == "FAIL" for r in results)
print(f"\n{len(results) - failed} passed, {failed} failed. Saved reports/test_results.csv")
