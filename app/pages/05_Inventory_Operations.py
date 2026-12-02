import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import streamlit as st
import pandas as pd
from utils.data_loader import load_all
from utils.formatting import money, pct, num
from components.sidebar import render_sidebar
from components.filters import multiselect_filter
from components.charts import bar_chart

st.set_page_config(page_title="Inventory & Operations", layout="wide")
render_sidebar()

@st.cache_data
def get_data():
    return load_all()
data = get_data()
inv = data["inventory"].copy()
products = data["products"].copy()
orders = data["orders"].copy()
expenses = data["expenses"].copy()

st.title("Inventory & Operations")

with st.sidebar:
    st.markdown("### Filters")
    cats = multiselect_filter("Category", sorted(products["category"].unique()), key="inv_cat")
    whs = multiselect_filter("Warehouse", sorted(inv["warehouse"].unique()), key="inv_wh")

i = inv.copy()
if cats:
    pids = products[products["category"].isin(cats)]["product_id"].tolist()
    i = i[i["product_id"].isin(pids)]
if whs:
    i = i[i["warehouse"].isin(whs)]

k1,k2,k3,k4 = st.columns(4)
k1.metric("Inventory Value", money(i["inventory_value"].sum()))
k2.metric("Avg Stock", num(i["stock_quantity"].mean()))
k3.metric("Stockout Rate", pct(i["stockout_flag"].mean()))
k4.metric("Units Sold (period)", num(i["units_sold_period"].sum()))

st.markdown("---")
# Slow-moving
slow = i.groupby("product_id").agg(sold=("units_sold_period","sum"), stock=("stock_quantity","mean")).reset_index()
slow = slow.merge(products[["product_id","product_name","category"]], on="product_id")
slow = slow.sort_values("sold").head(20)
st.markdown("### Slow-Moving Products")
st.dataframe(slow[["product_name","category","stock","sold"]], use_container_width=True)

# Stockouts by product
stockout = i.groupby("product_id").agg(stockouts=("stockout_flag","sum"), snaps=("snapshot_date","count")).reset_index()
stockout["rate"] = stockout["stockouts"]/stockout["snaps"]
stockout = stockout.merge(products[["product_id","product_name","category"]], on="product_id")
stockout = stockout.sort_values("rate", ascending=False).head(15)
st.markdown("### Stockout Rate by Product")
st.dataframe(stockout[["product_name","category","stockouts","snaps","rate"]], use_container_width=True)

# Inventory by warehouse
wh = i.groupby("warehouse").agg(value=("inventory_value","sum"), stock=("stock_quantity","sum")).reset_index()
st.plotly_chart(bar_chart(wh, "warehouse", "value", "Inventory Value by Warehouse"), use_container_width=True)

# Expenses
st.markdown("### Operating Expenses")
exp = expenses.copy()
ed = exp.groupby("department")["amount"].sum().reset_index().sort_values("amount", ascending=False)
st.plotly_chart(bar_chart(ed, "department", "amount", "Expenses by Department"), use_container_width=True)

csv = i.to_csv(index=False).encode("utf-8")
st.download_button("Download inventory (CSV)", data=csv, file_name="inventory.csv", mime="text/csv")
