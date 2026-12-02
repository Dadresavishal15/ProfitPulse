"""ProfitPulse Home page."""

import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import streamlit as st
from utils.data_loader import load_all
from components.sidebar import render_sidebar

st.set_page_config(page_title="ProfitPulse", page_icon="P", layout="wide")

data = load_all()

render_sidebar()

st.title("ProfitPulse")
st.subheader("Business Performance & Profitability Intelligence")
st.caption("Turn Business Data Into Profitable Decisions.")
st.markdown("---")

st.markdown("""
### About this project
ProfitPulse is a business performance and profitability intelligence platform built for
Nova Retail Group (a fictional multi-channel retail company).

It helps management answer: **Where is our business performing well, where are we losing money,
what is causing the problem, and what should we do next?**

All data is **synthetic** and used for demonstration and portfolio purposes.
""")

c1, c2, c3, c4 = st.columns(4)
c1.metric("Customers", f"{len(data['customers']):,}")
c2.metric("Products", f"{len(data['products']):,}")
c3.metric("Orders", f"{len(data['orders']):,}")
c4.metric("Order Items", f"{len(data['items']):,}")

st.markdown("### Navigate")
st.write("Use the sidebar to open a page: Executive Overview, Product Profitability, "
         "Customer Intelligence, Marketing ROI, Inventory & Operations, Profit Leakage, Data Explorer.")

st.markdown("### Data Disclosure")
st.info("This project uses synthetic data. No real customer or company data is used.")
