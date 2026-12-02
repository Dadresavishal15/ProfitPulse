import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import streamlit as st
import pandas as pd
from utils.data_loader import load_all
from utils.formatting import money, pct, num
from components.sidebar import render_sidebar
from components.filters import multiselect_filter
from components.charts import bar_chart, scatter_chart

st.set_page_config(page_title="Marketing ROI", layout="wide")
render_sidebar()

@st.cache_data
def get_data():
    return load_all()
data = get_data()
campaigns = data["campaigns"].copy()
orders = data["orders"].copy()

st.title("Marketing ROI")

with st.sidebar:
    st.markdown("### Filters")
    channels = multiselect_filter("Marketing Channel", sorted(campaigns["marketing_channel"].unique()), key="mk_chan")
    regions = multiselect_filter("Region", sorted(campaigns["campaign_region"].unique()), key="mk_reg")
    types = multiselect_filter("Campaign Type", sorted(campaigns["campaign_type"].unique()), key="mk_type")

c = campaigns.copy()
if channels: c = c[c["marketing_channel"].isin(channels)]
if regions: c = c[c["campaign_region"].isin(regions)]
if types: c = c[c["campaign_type"].isin(types)]

c["conversion_rate"] = c["conversions"] / c["clicks"].replace(0, pd.NA)
c["cpa"] = c["marketing_spend"] / c["conversions"].replace(0, pd.NA)
c["cpc"] = c["marketing_spend"] / c["clicks"].replace(0, pd.NA)
c["roi_proxy"] = (c["conversions"] * 1000 - c["marketing_spend"]) / c["marketing_spend"].replace(0, pd.NA)

k1,k2,k3,k4 = st.columns(4)
k1.metric("Total Spend", money(c["marketing_spend"].sum()))
k2.metric("Total Conversions", num(c["conversions"].sum()))
k3.metric("Avg Conversion Rate", pct(c["conversion_rate"].mean()))
k4.metric("Avg CPA", money(c["cpa"].mean()))

st.markdown("---")
col1, col2 = st.columns(2)
with col1:
    agg = c.groupby("marketing_channel").agg(spend=("marketing_spend","sum"), conv=("conversions","sum")).reset_index()
    st.plotly_chart(bar_chart(agg, "marketing_channel", "spend", "Spend by Channel"), use_container_width=True)
with col2:
    st.plotly_chart(bar_chart(agg, "marketing_channel", "conv", "Conversions by Channel"), use_container_width=True)

st.markdown("### Campaign Performance Ranking")
rank = c.sort_values("roi_proxy", ascending=False)[["campaign_id","campaign_name","marketing_channel","marketing_spend","conversions","conversion_rate","cpa","roi_proxy"]]
st.dataframe(rank.head(30), use_container_width=True)

st.markdown("### Poor Performing Campaigns (high spend, low conversions)")
med_spend = c["marketing_spend"].median()
med_conv = c["conversions"].median()
poor = c[(c["marketing_spend"] > med_spend) & (c["conversions"] < med_conv)]
st.dataframe(poor[["campaign_id","campaign_name","marketing_channel","marketing_spend","conversions","cpa"]], use_container_width=True)

csv = c.to_csv(index=False).encode("utf-8")
st.download_button("Download campaigns (CSV)", data=csv, file_name="marketing.csv", mime="text/csv")
