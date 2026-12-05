# Fraud dashboard. Run from the project folder:  streamlit run app/streamlit_app.py
import altair as alt
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Fraud Dashboard", layout="wide")


@st.cache_data  # read the files only once
def load_data():
    tx = pd.read_csv("data/clean/transactions_flagged.csv", parse_dates=["transaction_time"])
    merchants = pd.read_csv("data/clean/merchants_clean.csv")
    tx = tx.merge(merchants[["merchant_id", "merchant_category"]], on="merchant_id", how="left")
    tx["month"] = tx["transaction_time"].dt.strftime("%Y-%m")
    return tx


# ---------- Style (CSS) ----------
st.markdown("""
<style>
/* title with a colour gradient */
h1 {
    background: linear-gradient(90deg, #4c9be8, #a78bfa);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}
/* the 4 number boxes look like cards */
[data-testid="stMetric"] {
    background: #151b2b;
    border: 1px solid #26304a;
    border-left: 4px solid #4c9be8;
    border-radius: 14px;
    padding: 16px 20px;
    transition: transform 0.2s, box-shadow 0.2s;
}
/* smaller numbers so long amounts are not cut off */
[data-testid="stMetricValue"] {
    font-size: 1.6rem;
}
/* a card lifts up when the mouse is on it */
[data-testid="stMetric"]:hover {
    transform: translateY(-5px);
    box-shadow: 0 8px 24px rgba(76, 155, 232, 0.35);
}
/* space and line under each chart heading */
h3 {
    border-bottom: 1px solid #26304a;
    padding-bottom: 8px;
    margin-top: 24px;
}
</style>
""", unsafe_allow_html=True)

data = load_data()
st.title("Credit Card Fraud Dashboard")
st.caption("Data source: synthetic data from src/generate_data.py, cleaned file data/clean/transactions_flagged.csv "
           "(shop category from merchants_clean.csv)")

# ---------- Sidebar filters ----------
st.sidebar.header("Filters")
filtered = data
for column, label in [("month", "Month"), ("city", "City"),
                      ("merchant_category", "Shop category"), ("channel", "Channel")]:
    chosen = st.sidebar.multiselect(label, sorted(data[column].unique()))
    if chosen:  # nothing chosen means show everything
        filtered = filtered[filtered[column].isin(chosen)]

if filtered.empty:
    st.warning("No payments match these filters.")
    st.stop()

# ---------- KPI tiles ----------
col1, col2, col3, col4 = st.columns(4)
col1.metric("Payments", f"{len(filtered):,}")
col2.metric("Fraud payments", f"{filtered['is_fraud'].sum():,}")
col3.metric("Fraud rate", f"{filtered['is_fraud'].mean() * 100:.2f}%")
col4.metric("Fraud amount (Rs)", f"{filtered.loc[filtered['is_fraud'] == 1, 'amount'].sum():,.0f}")

# ---------- Charts ----------
def hover_chart(column, label, normal_width, big_width):
    # fraud rate and counts for each group
    table = filtered.groupby(column)["is_fraud"].agg(["mean", "sum", "count"]).reset_index()
    table["rate"] = table["mean"] * 100

    # remembers which bar the mouse is on
    hover = alt.selection_point(on="pointerover", fields=[column], empty=False, clear="pointerout")

    chart = alt.Chart(table).mark_bar(cornerRadiusTopLeft=6, cornerRadiusTopRight=6).encode(
        x=alt.X(f"{column}:O", title=label, axis=alt.Axis(labelAngle=0 if column != "merchant_category" else -35, labelOverlap=False)),
        y=alt.Y("rate:Q", title="Fraud rate %"),
        size=alt.condition(hover, alt.value(big_width), alt.value(normal_width)),  # bar gets wider
        color=alt.condition(hover, alt.value("#ff6b6b"), alt.value("#4c9be8")),    # and changes colour
        tooltip=[alt.Tooltip(f"{column}:O", title=label),
                 alt.Tooltip("rate:Q", title="Fraud rate %", format=".2f"),
                 alt.Tooltip("sum:Q", title="Fraud payments"),
                 alt.Tooltip("count:Q", title="All payments", format=",")],
    ).add_params(hover).properties(height=350)
    st.altair_chart(chart, width="stretch")


st.subheader("Fraud rate by month")
hover_chart("month", "Month", 60, 90)
st.subheader("Fraud rate by shop category")
hover_chart("merchant_category", "Shop category", 35, 55)
st.subheader("Fraud rate by hour of day")
hover_chart("hour", "Hour", 16, 28)
