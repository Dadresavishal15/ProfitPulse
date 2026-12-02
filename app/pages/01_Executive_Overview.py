import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import streamlit as st
import pandas as pd
import plotly.express as px
from utils.data_loader import load_all
from utils.calculations import kpis, monthly_series, build_insights, action_priority
from utils.formatting import money, pct, num
from components.sidebar import render_sidebar
from components.filters import date_filter, multiselect_filter
from components.kpi_cards import kpi_row
from components.charts import line_chart, bar_chart, pie_chart
from components.insights import render_insights, render_action_table

st.set_page_config(page_title="Executive Overview", layout="wide")
render_sidebar()

@st.cache_data
def get_data():
    return load_all()

data = get_data()
orders = data["orders"].copy()
items = data["items"].copy()
products = data["products"].copy()
customers = data["customers"].copy()

st.title("Executive Overview")
st.caption("High-level business performance.")

# Filters
with st.sidebar:
    st.markdown("### Filters")
    dr = date_filter(orders, key="eo_date")
    region_opts = sorted(orders["city"].unique().tolist())
    regions = multiselect_filter("Region (City)", region_opts, key="eo_region")
    cat_opts = sorted(products["category"].unique().tolist())
    categories = multiselect_filter("Category", cat_opts, key="eo_cat")
    chan_opts = sorted(orders["sales_channel"].unique().tolist())
    channels = multiselect_filter("Channel", chan_opts, key="eo_chan")

start, end = (dr if dr else (None, None))
if isinstance(start, (tuple, list)):
    start, end = start

# Apply filters
o = orders.copy()
if start is not None:
    o = o[pd.to_datetime(o["order_date"]) >= pd.to_datetime(start)]
if end is not None:
    o = o[pd.to_datetime(o["order_date"]) <= pd.to_datetime(end)]
if regions:
    o = o[o["city"].isin(regions)]
if channels:
    o = o[o["sales_channel"].isin(channels)]

# items filter via orders + category
it = items[items["order_id"].isin(o["order_id"])].copy()
if categories:
    prod_ids = products[products["category"].isin(categories)]["product_id"].tolist()
    it = it[it["product_id"].isin(prod_ids)]
    # also restrict orders? keep orders but revenue from items

k = kpis(data, o, it)
cols = st.columns(6)
cols[0].metric("Revenue", money(k["revenue"]))
cols[1].metric("Gross Profit", money(k["gross_profit"]))
cols[2].metric("Gross Margin", pct(k["gross_margin"]))
cols[3].metric("Total Orders", num(k["total_orders"]))
cols[4].metric("Total Customers", num(k["total_customers"]))
cols[5].metric("AOV", money(k["aov"]))

st.markdown("---")

# Charts
ms = monthly_series(o, it)
if not ms.empty:
    c1, c2 = st.columns(2)
    with c1:
        st.plotly_chart(line_chart(ms, "month", "revenue", "Revenue Trend"), use_container_width=True)
    with c2:
        st.plotly_chart(line_chart(ms, "month", "profit", "Profit Trend"), use_container_width=True)

c3, c4 = st.columns(2)
# Sales by channel
chan = o.groupby("sales_channel")["total_order_value"].sum().reset_index()
with c3:
    if not chan.empty:
        st.plotly_chart(bar_chart(chan, "sales_channel", "total_order_value", "Sales by Channel"), use_container_width=True)
# Revenue by region (city)
reg = o.groupby("city")["total_order_value"].sum().reset_index().sort_values("total_order_value", ascending=False).head(10)
with c4:
    if not reg.empty:
        st.plotly_chart(bar_chart(reg, "city", "total_order_value", "Revenue by City"), use_container_width=True)

# Top categories
cat_rev = it.merge(products[["product_id","category"]], on="product_id").groupby("category")["net_revenue"].sum().reset_index().sort_values("net_revenue", ascending=False)
if not cat_rev.empty:
    st.plotly_chart(bar_chart(cat_rev, "category", "net_revenue", "Revenue by Category"), use_container_width=True)

# Insights
st.markdown("### Key Insights")
ins = build_insights(data, o, it, {})
render_insights(ins[:8])

# Download
st.markdown("### Download")
csv = o.to_csv(index=False).encode("utf-8")
st.download_button("Download filtered orders (CSV)", data=csv, file_name="executive_orders.csv", mime="text/csv")
