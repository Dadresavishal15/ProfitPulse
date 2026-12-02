import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import streamlit as st
import pandas as pd
from utils.data_loader import load_all
from utils.calculations import rfm_segments, kpis
from utils.formatting import money, pct, num
from components.sidebar import render_sidebar
from components.filters import date_filter, multiselect_filter
from components.charts import bar_chart, pie_chart, line_chart
from components.insights import render_insights

st.set_page_config(page_title="Customer Intelligence", layout="wide")
render_sidebar()

@st.cache_data
def get_data():
    return load_all()
data = get_data()
orders, customers = data["orders"].copy(), data["customers"].copy()
items = data["items"].copy()

st.title("Customer Intelligence")

with st.sidebar:
    st.markdown("### Filters")
    dr = date_filter(orders, key="ci_date")
    regions = multiselect_filter("Region (City)", sorted(orders["city"].unique()), key="ci_reg")
    channels = multiselect_filter("Channel", sorted(orders["sales_channel"].unique()), key="ci_chan")
    segs = multiselect_filter("Segment", sorted(customers["customer_segment"].unique()), key="ci_seg")

start, end = (dr if dr else (None, None))
if isinstance(start, (tuple, list)): start, end = start

o = orders.copy()
if start is not None: o = o[pd.to_datetime(o["order_date"]) >= pd.to_datetime(start)]
if end is not None: o = o[pd.to_datetime(o["order_date"]) <= pd.to_datetime(end)]
if regions: o = o[o["city"].isin(regions)]
if channels: o = o[o["sales_channel"].isin(channels)]
if segs:
    cids = customers[customers["customer_segment"].isin(segs)]["customer_id"].tolist()
    o = o[o["customer_id"].isin(cids)]

it = items[items["order_id"].isin(o["order_id"])].copy()
k = kpis(data, o, it)
c1,c2,c3,c4 = st.columns(4)
c1.metric("Total Customers", num(k["total_customers"]))
c2.metric("Revenue", money(k["revenue"]))
c3.metric("AOV", money(k["aov"]))
c4.metric("Orders", num(k["total_orders"]))

# New vs returning
cust_orders = o[o["order_status"]=="Completed"].groupby("customer_id")["order_id"].nunique()
returning = int((cust_orders > 1).sum())
newc = int((cust_orders == 1).sum())
st.markdown("### New vs Returning Customers")
nv = pd.DataFrame({"type":["New","Returning"], "count":[newc, returning]})
st.plotly_chart(pie_chart(nv, "type", "count", "Customer Split"), use_container_width=True)

# RFM
try:
    rfm = rfm_segments(customers, o)
    seg_counts = rfm["segment"].value_counts().reset_index()
    seg_counts.columns = ["segment","count"]
    st.plotly_chart(bar_chart(seg_counts, "segment", "count", "RFM Segments"), use_container_width=True)
    st.markdown("### At-Risk Customers")
    at_risk = rfm[rfm["segment"]=="At-Risk"].sort_values("monetary", ascending=False).head(20)
    st.dataframe(at_risk[["customer_id","recency","frequency","monetary","segment"]], use_container_width=True)
except Exception as e:
    st.warning(f"RFM unavailable: {e}")

# CLV by segment
clv = o[o["order_status"]=="Completed"].merge(customers[["customer_id","customer_segment"]], on="customer_id")
clv_agg = clv.groupby("customer_segment").agg(customers=("customer_id","nunique"), revenue=("total_order_value","sum")).reset_index()
clv_agg["clv"] = clv_agg["revenue"]/clv_agg["customers"]
st.plotly_chart(bar_chart(clv_agg, "customer_segment", "clv", "CLV by Segment"), use_container_width=True)

# Cohort retention (simple monthly new customers)
o2 = o[o["order_status"]=="Completed"].copy()
o2["order_date"] = pd.to_datetime(o2["order_date"])
o2["month"] = o2["order_date"].dt.to_period("M").astype(str)
first = o2.groupby("customer_id")["order_date"].min().dt.to_period("M").astype(str).rename("cohort")
o2 = o2.merge(first, on="customer_id")
cohort = o2.groupby(["cohort","month"])["customer_id"].nunique().reset_index()
st.markdown("### Cohort Activity")
st.dataframe(cohort.head(40), use_container_width=True)

csv = rfm.to_csv(index=False).encode("utf-8") if 'rfm' in locals() else b""
if csv:
    st.download_button("Download RFM (CSV)", data=csv, file_name="rfm.csv", mime="text/csv")
