"""Insights rendering for ProfitPulse."""

import streamlit as st
import pandas as pd


def render_insights(insights):
    if not insights:
        st.info("No insights generated for current filters.")
        return
    for ins in insights:
        sev = ins.get("severity", "Medium")
        color = {"Critical": "red", "High": "orange", "Medium": "blue", "Low": "green"}.get(sev, "blue")
        with st.container():
            st.markdown(f"**{ins['title']}**  \n"
                        f"Severity: :{color}[{sev}] | Category: {ins['category']} | Priority: {ins.get('priority','')}")
            c1, c2, c3 = st.columns(3)
            c1.metric("Current", ins.get("current"))
            c2.metric("Comparison", ins.get("comparison"))
            c3.metric("Financial Impact", f"Rs {ins.get('financial_impact',0):,.0f}")
            st.caption(f"Recommended action: {ins.get('recommended_action','')}")
            st.markdown("---")


def render_action_table(df):
    if df is None or df.empty:
        st.info("No actions.")
        return
    st.dataframe(df, use_container_width=True)
