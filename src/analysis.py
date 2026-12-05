# analysis.py
# Calculates the main numbers (KPIs) and makes 4 charts.
# Run from the project folder:  python src/analysis.py
import json
import os

import matplotlib
matplotlib.use("Agg")  # save charts to files without opening a window
import matplotlib.pyplot as plt
import pandas as pd

os.makedirs("reports/charts", exist_ok=True)

tx = pd.read_csv("data/clean/transactions_clean.csv", parse_dates=["transaction_time"])
merchants = pd.read_csv("data/clean/merchants_clean.csv")
tx = tx.merge(merchants[["merchant_id", "merchant_category"]], on="merchant_id", how="left")

fraud = tx[tx["is_fraud"] == 1]
normal = tx[tx["is_fraud"] == 0]
# Assumption: "night" means hour 0 to 5, the same as the odd-hour rule
night = tx["hour"] <= 5

# ---------- KPIs ----------
# Assumption: is_fraud = 1 is the correct answer for whether a payment is fraud
# Assumption: all amounts are in rupees
kpis = {
    "total_payments": len(tx),
    "total_amount": round(float(tx["amount"].sum()), 2),
    "fraud_payments": len(fraud),
    "fraud_rate_pct": round(float(tx["is_fraud"].mean() * 100), 2),
    "fraud_amount": round(float(fraud["amount"].sum()), 2),
    "fraud_amount_share_pct": round(float(fraud["amount"].sum() / tx["amount"].sum() * 100), 2),
    "avg_fraud_amount": round(float(fraud["amount"].mean()), 2),
    "avg_normal_amount": round(float(normal["amount"].mean()), 2),
    "night_fraud_rate_pct": round(float(tx[night]["is_fraud"].mean() * 100), 2),
    "day_fraud_rate_pct": round(float(tx[~night]["is_fraud"].mean() * 100), 2),
}
with open("reports/kpis.json", "w") as f:
    json.dump(kpis, f, indent=2)
print(json.dumps(kpis, indent=2))


# ---------- Charts ----------
def fraud_rate(column):
    # percentage of payments that are fraud, for each group
    return tx.groupby(column)["is_fraud"].mean() * 100


def save_chart(data, kind, title, x_label, file_name):
    fig, ax = plt.subplots(figsize=(10, 5))
    if kind == "line":
        ax.plot(data.index.astype(str), data.values, marker="o", linewidth=2, color="#2a78d6")
    else:
        ax.bar(data.index.astype(str), data.values, color="#2a78d6")
    ax.set_title(title)
    ax.set_xlabel(x_label)
    ax.set_ylabel("Fraud rate (% of payments)")
    ax.set_ylim(0, data.max() * 1.15)  # start at 0 so the chart is not misleading
    ax.spines[["top", "right"]].set_visible(False)
    if file_name in ("fraud_by_city", "fraud_by_category"):
        plt.xticks(rotation=45, ha="right")  # tilt long names so they do not overlap
    fig.tight_layout()
    fig.savefig(f"reports/charts/{file_name}.png", dpi=150)
    plt.close(fig)


# 1. Monthly trend
monthly = fraud_rate(tx["transaction_time"].dt.strftime("%Y-%m"))
save_chart(monthly, "line", "Fraud rate by month (2025)", "Month", "monthly_trend")

# 2. By region
# Assumption: "region" means the city where the payment happened.
# Payments with an unknown city are left out of this chart only.
by_city = fraud_rate("city").drop("Unknown", errors="ignore").sort_values(ascending=False)
save_chart(by_city, "bar", "Fraud rate by city", "City of payment", "fraud_by_city")

# 3. By shop category
by_category = fraud_rate("merchant_category").sort_values(ascending=False)
save_chart(by_category, "bar", "Fraud rate by shop category", "Shop category", "fraud_by_category")

# 4. Problem area: time of day
save_chart(fraud_rate("hour"), "bar", "Fraud rate by hour of day", "Hour (0 = midnight)", "fraud_by_hour")

print("Saved reports/kpis.json and 4 charts in reports/charts")
