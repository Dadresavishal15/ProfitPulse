import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import streamlit as st
import pandas as pd
from utils.data_loader import load_all
from utils.calculations import kpis
from utils.formatting import money, pct, num
from components.sidebar import render_sidebar
from components.filters import date_filter, multiselect_filter
from components.charts import bar_chart, scatter_chart

st.set_page_config(page_title="Product Profitability", layout="wide")
render_sidebar()

@st.cache_data
def get_data():
    return load_all()
data = get_data()
orders, items, products = data["orders"].copy(), data["items"].copy(), data["products"].copy()

st.title("Product Profitability")

with st.sidebar:
    st.markdown("### Filters")
    dr = date_filter(orders, key="pp_date")
    cats = multiselect_filter("Category", sorted(products["category"].unique()), key="pp_cat")
    regions = multiselect_filter("Region (City)", sorted(orders["city"].unique()), key="pp_reg")
    channels = multiselect_filter("Channel", sorted(orders["sales_channel"].unique()), key="pp_chan")

start, end = (dr if dr else (None, None))
if isinstance(start, (tuple, list)):
    start, end = start

o = orders.copy()
if start is not None: o = o[pd.to_datetime(o["order_date"]) >= pd.to_datetime(start)]
if end is not None: o = o[pd.to_datetime(o["order_date"]) <= pd.to_datetime(end)]
if regions: o = o[o["city"].isin(regions)]
if channels: o = o[o["sales_channel"].isin(channels)]

it = items[items["order_id"].isin(o["order_id"])].copy()
if cats:
    pids = products[products["category"].isin(cats)]["product_id"].tolist()
    it = it[it["product_id"].isin(pids)]

# Product summary
prod = it.groupby("product_id").agg(revenue=("net_revenue","sum"), profit=("gross_profit","sum"), qty=("quantity","sum"), discount=("discount_amount","sum")).reset_index()
prod = prod.merge(products[["product_id","product_name","category"]], on="product_id")
prod["margin"] = prod["profit"] / prod["revenue"].replace(0, pd.NA)
prod["margin"] = prod["margin"].fillna(0)

k = kpis(data, o, it)
c1,c2,c3,c4 = st.columns(4)
c1.metric("Revenue", money(k["revenue"]))
c2.metric("Gross Profit", money(k["gross_profit"]))
c3.metric("Gross Margin", pct(k["gross_margin"]))
c4.metric("Discount", money(k["discount"]))

st.markdown("---")
top_rev = prod.sort_values("revenue", ascending=False).head(15)
top_prof = prod.sort_values("profit", ascending=False).head(15)
col1, col2 = st.columns(2)
with col1:
    st.plotly_chart(bar_chart(top_rev, "product_name", "revenue", "Top Products by Revenue"), use_container_width=True)
with col2:
    st.plotly_chart(bar_chart(top_prof, "product_name", "profit", "Top Products by Profit"), use_container_width=True)

# Low margin high revenue
low_margin = prod[(prod["revenue"] >= prod["revenue"].quantile(0.7)) & (prod["margin"] < 0.15)].sort_values("revenue", ascending=False).head(15)
st.markdown("### Low-Margin, High-Revenue Products")
if not low_margin.empty:
    st.dataframe(low_margin[["product_name","category","revenue","profit","margin"]], use_container_width=True)
else:
    st.info("No low-margin high-revenue products in current filters.")

# Scatter
if not prod.empty:
    st.plotly_chart(scatter_chart(prod, "revenue", "margin", size="qty", color="category", title="Revenue vs Margin"), use_container_width=True)

# Returns by product
ret_items = it.copy()
if "returned_quantity" in ret_items:
    rprod = ret_items.groupby("product_id").agg(returned=("returned_quantity","sum"), sold=("quantity","sum")).reset_index()
    rprod = rprod.merge(products[["product_id","product_name","category"]], on="product_id")
    rprod["return_rate"] = rprod["returned"] / rprod["sold"].replace(0, pd.NA)
    rprod = rprod.sort_values("return_rate", ascending=False).head(15)
    st.markdown("### Returns by Product")
    st.dataframe(rprod[["product_name","category","sold","returned","return_rate"]], use_container_width=True)

# Category performance
cat = it.merge(products[["product_id","category"]], on="product_id").groupby("category").agg(revenue=("net_revenue","sum"), profit=("gross_profit","sum")).reset_index()
cat["margin"] = cat["profit"]/cat["revenue"].replace(0,pd.NA)
st.plotly_chart(bar_chart(cat, "category", "profit", "Profit by Category"), use_container_width=True)

csv = prod.to_csv(index=False).encode("utf-8")
st.download_button("Download product analysis (CSV)", data=csv, file_name="product_profitability.csv", mime="text/csv")
