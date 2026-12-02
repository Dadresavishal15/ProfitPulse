"""Reusable filters for ProfitPulse."""

import pandas as pd
import streamlit as st


def date_filter(orders, key="date"):
    if orders.empty:
        return None, None
    mn = pd.to_datetime(orders["order_date"]).min().date()
    mx = pd.to_datetime(orders["order_date"]).max().date()
    return st.date_input("Date range", value=(mn, mx), min_value=mn, max_value=mx, key=key)


def multiselect_filter(label, options, key):
    return st.multiselect(label, options=sorted(set(options)), default=[], key=key)
