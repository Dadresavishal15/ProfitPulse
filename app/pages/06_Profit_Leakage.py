import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import streamlit as st
import pandas as pd
from utils.data_loader import load_all
from utils.calculations import build_insights, action_priority, monthly_series, forecast_monthly
from utils.formatting import money, pct, num
from components.sidebar import render_sidebar
from components.filters import date_filter, multiselect_filter
from components.insights import render_insights, render_action_table
from components.charts import line_chart

st.set_page_config(page_title="Profit Leakage", layout="wide")
render_sidebar()

@st.cache_data
def get_data():
    return load_all()
data = get_data()
orders, items, products = data["orders"].copy(), data["items"].copy(), data["products"].copy()

st.title("Profit Leakage & Decision Center")

with st.sidebar:
    st.markdown("### Filters")
    dr = date_filter(orders, key="pl_date")
    regions = multiselect_filter("Region (City)", sorted(orders["city"].unique()), key="pl_reg")
    cats = multiselect_filter("Category", sorted(products["category"].unique()), key="pl_cat")
    channels = multiselect_filter("Channel", sorted(orders["sales_channel"].unique()), key="pl_chan")

start, end = (dr if dr else (None, None))
if isinstance(start, (tuple, list)): start, end = start

o = orders.copy()
if start is not None: o = o[pd.to_datetime(o["order_date"]) >= pd.to_datetime(start)]
if end is not None: o = o[pd.to_datetime(o["order_date"]) <= pd.to_datetime(end)]
if regions: o = o[o["city"].isin(regions)]
if channels: o = o[o["sales_channel"].isin(channels)]
it = items[items["order_id"].isin(o["order_id"])].copy()
if cats:
    pids = products[products["category"].isin(cats)]["product_id"].tolist()
    it = it[it["product_id"].isin(pids)]

ins = build_insights(data, o, it, {})
st.markdown("### Insights")
render_insights(ins)

st.markdown("### Action Priority")
acts = action_priority(ins)
render_action_table(acts)

# Forecast
st.markdown("### Forecast")
ms = monthly_series(o, it)
if not ms.empty:
    hist, fc = forecast_monthly(ms, periods=6)
    st.plotly_chart(line_chart(hist, "month", "revenue", "Historical Revenue"), use_container_width=True)
    if fc is not None:
        st.markdown("#### Scenario Forecast (next 6 months)")
        st.dataframe(fc, use_container_width=True)
        st.caption("Methodology: trend extrapolation with +/-10% scenarios. Synthetic data; not for real prediction.")

# Estimated profit leakage
leakage = 0
for ins in ins:
    leakage += abs(ins.get("financial_impact", 0))
st.metric("Estimated Profit Leakage", money(leakage))

csv = acts.to_csv(index=False).encode("utf-8") if not acts.empty else b""
if csv:
    st.download_button("Download action plan (CSV)", data=csv, file_name="actions.csv", mime="text/csv")
