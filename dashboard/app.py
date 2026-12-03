from pathlib import Path
import os
import pandas as pd
import streamlit as st
import plotly.express as px

ROOT = Path(__file__).resolve().parents[1]
OUT = Path(os.getenv("PROCESSED_DIR", ROOT / "data" / "processed"))

st.set_page_config(page_title="Banking Fraud Analytics", page_icon="🏦", layout="wide")
st.title("🏦 Banking Fraud & Transaction Risk Analytics")
st.caption("PaySim synthetic mobile-money data | Analytical dashboard")

required = ["kpi_summary.csv", "transactions_by_type.csv", "fraud_by_type.csv",
            "hourly_activity.csv", "fraud_by_hour.csv", "flag_confusion_matrix.csv",
            "amount_distribution.csv"]
missing = [f for f in required if not (OUT / f).exists()]
if missing:
    st.warning("Analysis outputs not found. Run `python src/run_analysis.py` first.")
    st.code("python src/run_analysis.py")
    st.stop()

def load(name):
    return pd.read_csv(OUT / name)

kpi = load("kpi_summary.csv").iloc[0]
c1,c2,c3,c4 = st.columns(4)
c1.metric("Transactions", f"{int(kpi.total_transactions):,}")
c2.metric("Transaction amount", f"{kpi.total_transaction_amount:,.2f}")
c3.metric("Fraud-labelled transactions", f"{int(kpi.fraud_transactions):,}")
c4.metric("Fraud rate", f"{kpi.fraud_rate:.3%}")

st.info("Amounts are in the dataset's simulated units. PaySim is synthetic data, not real bank records.")
left, right = st.columns(2)
by_type = load("transactions_by_type.csv")
left.subheader("Transaction volume by type")
left.plotly_chart(px.bar(by_type, x="type", y="transaction_count", color="type"), use_container_width=True)
fraud_type = load("fraud_by_type.csv")
right.subheader("Fraud-labelled transactions by type")
right.plotly_chart(px.bar(fraud_type, x="type", y="fraud_count", color="type"), use_container_width=True)

left, right = st.columns(2)
hour = load("hourly_activity.csv")
left.subheader("Transaction activity by hour")
left.plotly_chart(px.line(hour, x="hour_of_day", y="transaction_count", markers=True), use_container_width=True)
fhour = load("fraud_by_hour.csv")
right.subheader("Fraud-labelled transaction count by hour")
right.plotly_chart(px.bar(fhour, x="hour_of_day", y="fraud_count"), use_container_width=True)

st.subheader("Existing simulated flag vs dataset fraud label")
cm = load("flag_confusion_matrix.csv")
pivot = cm.pivot(index="actual_fraud_label", columns="system_flag", values="transaction_count").fillna(0)
pivot.index = ["Not fraud label (0)", "Fraud label (1)"][:len(pivot.index)]
st.dataframe(pivot, use_container_width=True)

st.subheader("Download analytical tables")
for name in required:
    data = (OUT / name).read_bytes()
    st.download_button(f"Download {name}", data=data, file_name=name, mime="text/csv")
