"""Load ProfitPulse data for the Streamlit app."""

import os
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PROC = os.path.join(ROOT, "data", "processed")
RAW = os.path.join(ROOT, "data", "raw")


def _path(name):
    p = os.path.join(PROC, name)
    if os.path.exists(p):
        return p
    return os.path.join(RAW, name)


def load_all():
    customers = pd.read_csv(_path("customers.csv"))
    products = pd.read_csv(_path("products.csv"))
    orders = pd.read_csv(_path("orders.csv"))
    items = pd.read_csv(_path("order_items.csv"))
    returns = pd.read_csv(_path("returns.csv"))
    campaigns = pd.read_csv(_path("marketing_campaigns.csv"))
    inventory = pd.read_csv(_path("inventory_snapshots.csv"))
    expenses = pd.read_csv(_path("operating_expenses.csv"))
    # parse dates
    customers["signup_date"] = pd.to_datetime(customers["signup_date"], errors="coerce")
    customers["first_purchase_date"] = pd.to_datetime(customers["first_purchase_date"], errors="coerce")
    products["unit_cost"] = pd.to_numeric(products["unit_cost"], errors="coerce")
    products["selling_price"] = pd.to_numeric(products["selling_price"], errors="coerce")
    orders["order_date"] = pd.to_datetime(orders["order_date"], errors="coerce")
    items["net_revenue"] = pd.to_numeric(items["net_revenue"], errors="coerce")
    items["gross_profit"] = pd.to_numeric(items["gross_profit"], errors="coerce")
    returns["return_date"] = pd.to_datetime(returns["return_date"], errors="coerce")
    campaigns["campaign_start"] = pd.to_datetime(campaigns["campaign_start"], errors="coerce")
    campaigns["campaign_end"] = pd.to_datetime(campaigns["campaign_end"], errors="coerce")
    inventory["snapshot_date"] = pd.to_datetime(inventory["snapshot_date"], errors="coerce")
    expenses["expense_date"] = pd.to_datetime(expenses["expense_date"], errors="coerce")
    return {
        "customers": customers,
        "products": products,
        "orders": orders,
        "items": items,
        "returns": returns,
        "campaigns": campaigns,
        "inventory": inventory,
        "expenses": expenses,
    }


def filter_orders(orders, start, end, regions, categories, channels):
    df = orders.copy()
    if start is not None:
        df = df[df["order_date"] >= pd.to_datetime(start)]
    if end is not None:
        df = df[df["order_date"] <= pd.to_datetime(end)]
    if regions:
        df = df[df["city"].isin(regions) | df.get("region", pd.Series()).isin(regions)]
    # region filter is city-based; handle separately outside
    if channels:
        df = df[df["sales_channel"].isin(channels)]
    return df


def filter_by_region_city(df, regions):
    if not regions:
        return df
    if "city" in df.columns:
        return df[df["city"].isin(regions)]
    if "region" in df.columns:
        return df[df["region"].isin(regions)]
    return df
