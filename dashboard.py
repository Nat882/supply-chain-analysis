"""Run after python analyse.py: streamlit run dashboard.py."""
from pathlib import Path
import json
import pandas as pd
import streamlit as st

OUT = Path(__file__).resolve().parent / "outputs" / "processed"
st.set_page_config(page_title="Supply Chain Performance", layout="wide")
st.title("E-commerce Supply Chain Performance")
st.caption("Olist historical marketplace data | Delivered-order SLA; sales exposure is not realised loss.")
if not (OUT / "kpis.json").exists():
    st.info("Run python analyse.py with the required data before opening this dashboard.")
    st.stop()

def read(name):
    return pd.read_csv(OUT / f"{name}.csv")

k = json.loads((OUT / "kpis.json").read_text())
cols = st.columns(4)
cols[0].metric("Eligible delivered orders", f"{k['eligible_delivered_orders']:,}")
cols[1].metric("On-time delivery", f"{k['on_time_pct']:.1f}%")
cols[2].metric("Median lead time", f"{k['median_lead_days']:.1f} days")
cols[3].metric("Delayed sales exposure", f"R$ {k['delayed_sales_brl']:,.0f}")
st.caption("KPIs are overall and unfiltered. Segment thresholds below affect displayed rankings only.")
overview, operations, commercial = st.tabs(["Executive overview", "Operational performance", "Commercial impact"])
with overview:
    month = read("monthly")
    include_boundary = st.checkbox("Include boundary months", value=False)
    if not include_boundary:
        month = month.loc[~month.boundary_month]
    st.subheader("Purchased order volume")
    st.line_chart(month.set_index("month")["purchased_orders"])
    st.subheader("Delivered cohort delay rate (%)")
    st.line_chart(month.set_index("month")["delay_rate_pct"])
    st.caption("Purchase-month cohorts; recent months may have incomplete delivery outcomes.")
    dim = st.selectbox("Segment", ["categories","seller_states"])
    key = "category" if dim == "categories" else "seller_state"
    threshold = st.number_input("Minimum orders per segment", min_value=1, value=100 if dim=="categories" else 50)
    frame = read(dim)
    frame = frame.loc[frame.orders.ge(threshold)]
    st.bar_chart(frame.nlargest(12,"delay_rate_pct").set_index(key)["delay_rate_pct"])
    st.dataframe(frame, hide_index=True)
with operations:
    stages = read("fulfilment_stages")
    stages["delivery_status"] = stages.late.map({0:"On time",1:"Late"})
    st.subheader("Average fulfilment stage duration (days)")
    st.bar_chart(stages.set_index("delivery_status")[["approval_days","processing_days","transit_days"]], stack=True)
    st.caption("Complete valid timestamp chains only; descriptive differences, not proof of causality.")
    st.subheader("Seller scorecard")
    min_orders = st.number_input("Minimum seller orders", min_value=1, value=50)
    sellers = read("sellers")
    st.dataframe(sellers.loc[sellers.orders.ge(min_orders)].sort_values("delayed_sales", ascending=False), hide_index=True)
    st.caption("Seller attribution uses order-level outcomes; multi-seller orders can appear in multiple rows. Dispatch is a proxy.")
    if (OUT / "destination_routes.csv").exists():
        st.subheader("Origin/destination performance")
        routes = read("destination_routes")
        st.dataframe(routes.loc[routes.orders.ge(30)].sort_values("delay_rate_pct", ascending=False), hide_index=True)
with commercial:
    if (OUT / "reviews.csv").exists():
        st.subheader("Customer review scores by delivery band")
        reviews = read("reviews")
        st.bar_chart(reviews.set_index("delivery_band")["avg_review_score"])
        st.dataframe(reviews, hide_index=True)
        st.caption("Association only; only orders with reviews are represented.")
    else:
        st.info("Optional reviews CSV enables satisfaction analysis.")
    st.subheader("Hypothetical improvement scenario")
    reduction = st.slider("Relative reduction in delayed sales exposure (%)",0,100,25)
    cost = st.slider("Avoidable costs as share of affected sales (%)",0,20,5)
    investment = st.number_input("Implementation cost (R$)", min_value=0., value=10000.)
    avoided = k["delayed_sales_brl"]*reduction/100
    savings = avoided*cost/100
    a,b,c = st.columns(3)
    a.metric("Reduced sales exposure",f"R$ {avoided:,.0f}")
    b.metric("Potential cost savings",f"R$ {savings:,.0f}")
    c.metric("Potential net benefit",f"R$ {savings-investment:,.0f}")
    st.caption("Illustrative assumptions only; not measured savings, refunds or realised loss.")
