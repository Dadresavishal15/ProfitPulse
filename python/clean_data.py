"""
Clean the raw CSV exports and write analysis-ready files to data/processed.

Dates are parsed, numeric columns are standardised and helper columns such as
year, month and margin are added. The dashboard, Excel workbook and reports all
read from this processed layer rather than from the raw exports.
"""

import os

import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "data", "raw")
PROC = os.path.join(ROOT, "data", "processed")
os.makedirs(PROC, exist_ok=True)


def save(df, name):
    df.to_csv(os.path.join(PROC, name), index=False)


def clean_customers():
    df = pd.read_csv(os.path.join(RAW, "customers.csv"))
    df["signup_date"] = pd.to_datetime(df["signup_date"])
    df["first_purchase_date"] = pd.to_datetime(df["first_purchase_date"], errors="coerce")
    save(df, "customers.csv")
    return df


def clean_products():
    df = pd.read_csv(os.path.join(RAW, "products.csv"))
    df["gross_margin_pct"] = (df["selling_price"] - df["unit_cost"]) / df["selling_price"]
    save(df, "products.csv")
    return df


def clean_orders():
    df = pd.read_csv(os.path.join(RAW, "orders.csv"))
    df["order_date"] = pd.to_datetime(df["order_date"])
    df["order_year"] = df["order_date"].dt.year
    df["order_month"] = df["order_date"].dt.to_period("M").astype(str)
    df["order_quarter"] = df["order_date"].dt.to_period("Q").astype(str)
    save(df, "orders.csv")
    return df


def clean_items():
    df = pd.read_csv(os.path.join(RAW, "order_items.csv"))
    df["line_margin_pct"] = df["gross_profit"] / df["net_revenue"].replace(0, pd.NA)
    df["line_margin_pct"] = df["line_margin_pct"].fillna(0)
    save(df, "order_items.csv")
    return df


def clean_returns():
    df = pd.read_csv(os.path.join(RAW, "returns.csv"))
    df["return_date"] = pd.to_datetime(df["return_date"])
    save(df, "returns.csv")
    return df


def clean_campaigns():
    df = pd.read_csv(os.path.join(RAW, "marketing_campaigns.csv"))
    df["campaign_start"] = pd.to_datetime(df["campaign_start"])
    df["campaign_end"] = pd.to_datetime(df["campaign_end"])
    df["duration_days"] = (df["campaign_end"] - df["campaign_start"]).dt.days
    save(df, "marketing_campaigns.csv")
    return df


def clean_inventory():
    df = pd.read_csv(os.path.join(RAW, "inventory_snapshots.csv"))
    df["snapshot_date"] = pd.to_datetime(df["snapshot_date"])
    df["snapshot_month"] = df["snapshot_date"].dt.to_period("M").astype(str)
    save(df, "inventory_snapshots.csv")
    return df


def clean_expenses():
    df = pd.read_csv(os.path.join(RAW, "operating_expenses.csv"))
    df["expense_date"] = pd.to_datetime(df["expense_date"])
    df["expense_month"] = df["expense_date"].dt.to_period("M").astype(str)
    save(df, "operating_expenses.csv")
    return df


def main():
    clean_customers()
    clean_products()
    clean_orders()
    clean_items()
    clean_returns()
    clean_campaigns()
    clean_inventory()
    clean_expenses()
    print("Cleaned data written to", PROC)


if __name__ == "__main__":
    main()
