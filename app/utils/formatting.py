"""Formatting helpers for ProfitPulse."""

def money(x):
    if x is None or (isinstance(x, float) and pd_isna(x)):
        return "N/A"
    try:
        return "Rs " + format(float(x), ",.0f")
    except Exception:
        return str(x)

def pct(x):
    if x is None:
        return "N/A"
    try:
        return f"{float(x)*100:.1f}%"
    except Exception:
        return str(x)

def num(x):
    if x is None:
        return "N/A"
    try:
        return format(float(x), ",.0f")
    except Exception:
        return str(x)

import pandas as pd
def pd_isna(x):
    try:
        return pd.isna(x)
    except Exception:
        return False
