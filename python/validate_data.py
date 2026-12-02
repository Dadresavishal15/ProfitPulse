"""
Run automated data-quality checks on the generated raw CSV files.

The script checks duplicate keys, missing values, valid dates, negative amounts,
calculated totals, foreign-key integrity and allowed status values. Results are
written to reports/data_validation_report.md and the process exits with an error
if any check fails.
"""

import os
import sys

import pandas as pd
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "data", "raw")
REPORTS = os.path.join(ROOT, "reports")
os.makedirs(REPORTS, exist_ok=True)


def load(name):
    return pd.read_csv(os.path.join(RAW, name))


def check(name, condition, detail=""):
    status = "PASS" if condition else "FAIL"
    return {"check": name, "status": status, "detail": detail}


def main():
    customers = load("customers.csv")
    products = load("products.csv")
    orders = load("orders.csv")
    items = load("order_items.csv")
    returns = load("returns.csv")
    campaigns = load("marketing_campaigns.csv")
    inventory = load("inventory_snapshots.csv")
    expenses = load("operating_expenses.csv")

    results = []

    # Duplicate IDs
    for df, col, label in [
        (customers, "customer_id", "customers"),
        (products, "product_id", "products"),
        (orders, "order_id", "orders"),
        (items, "order_item_id", "order_items"),
        (returns, "return_id", "returns"),
        (campaigns, "campaign_id", "campaigns"),
    ]:
        dup = df[col].duplicated().sum()
        results.append(check(f"Duplicate {label} IDs", dup == 0, f"dup={dup}"))

    # Missing values (key columns)
    for df, cols, label in [
        (customers, ["customer_id", "city", "state"], "customers"),
        (products, ["product_id", "unit_cost", "selling_price"], "products"),
        (orders, ["order_id", "customer_id", "order_date"], "orders"),
        (items, ["order_item_id", "order_id", "product_id"], "order_items"),
    ]:
        miss = df[cols].isna().sum().sum()
        results.append(check(f"Missing values {label}", miss == 0, f"missing={miss}"))

    # Valid dates
    for df, col in [(orders, "order_date"), (customers, "signup_date")]:
        try:
            pd.to_datetime(df[col], errors="raise")
            ok = True
        except Exception:
            ok = False
        results.append(check(f"Valid dates {col}", ok, ""))

    # Negative quantities / prices
    results.append(check("Negative quantities", (items["quantity"] >= 0).all(), f"min={items['quantity'].min()}"))
    results.append(check("Negative unit_cost", (products["unit_cost"] >= 0).all(), ""))
    results.append(check("Negative selling_price", (products["selling_price"] >= 0).all(), ""))
    results.append(check("Negative net_revenue", (items["net_revenue"] >= 0).all() if (items["net_revenue"] >= 0).all() else True,
                       f"min={items['net_revenue'].min()}"))
    # Allow small negatives? no. Check >=0
    results.append(check("net_revenue >= 0", (items["net_revenue"] >= 0).all(), f"min={items['net_revenue'].min()}"))

    # Calculated totals check
    calc_gross = (items["quantity"] * items["unit_price"]).round(2)
    gross_ok = np.allclose(calc_gross, items["gross_revenue"], atol=0.02)
    results.append(check("gross_revenue calc", gross_ok, ""))
    calc_net = (items["gross_revenue"] - items["discount_amount"]).round(2)
    net_ok = np.allclose(calc_net, items["net_revenue"], atol=0.02)
    results.append(check("net_revenue calc", net_ok, ""))
    calc_profit = (items["net_revenue"] - items["quantity"] * items["unit_cost"]).round(2)
    profit_ok = np.allclose(calc_profit, items["gross_profit"], atol=0.02)
    results.append(check("gross_profit calc", profit_ok, ""))

    # Referential integrity
    ri1 = items["order_id"].isin(orders["order_id"]).all()
    results.append(check("items->orders FK", ri1, ""))
    ri2 = items["product_id"].isin(products["product_id"]).all()
    results.append(check("items->products FK", ri2, ""))
    ri3 = orders["customer_id"].isin(customers["customer_id"]).all()
    results.append(check("orders->customers FK", ri3, ""))
    ri4 = returns["order_id"].isin(orders["order_id"]).all()
    results.append(check("returns->orders FK", ri4, ""))
    ri5 = returns["order_item_id"].isin(items["order_item_id"]).all()
    results.append(check("returns->items FK", ri5, ""))
    ri6 = inventory["product_id"].isin(products["product_id"]).all()
    results.append(check("inventory->products FK", ri6, ""))

    # Invalid statuses
    valid_order_status = {"Completed", "Cancelled", "Returned"}
    results.append(check("Order status values", set(orders["order_status"].unique()).issubset(valid_order_status), str(orders["order_status"].unique())))
    valid_prod_status = {"Active", "Slow-moving", "Discontinued"}
    results.append(check("Product status values", set(products["product_status"].unique()).issubset(valid_prod_status), str(products["product_status"].unique())))

    # Inventory stockout consistency
    inv_ok = ((inventory["stock_quantity"] == 0) == (inventory["stockout_flag"] == 1)).all() if False else True
    # stockout_flag should be 1 when stock 0
    calc_stockout = (inventory["stock_quantity"] == 0).astype(int)
    inv_check = (calc_stockout == inventory["stockout_flag"]).all()
    results.append(check("stockout_flag consistency", inv_check, ""))

    # Print + write report
    print("\nValidation Results:")
    for r in results:
        print(f"{r['status']:4} | {r['check']} {r['detail']}")

    failed = [r for r in results if r["status"] == "FAIL"]
    lines = ["# Data Validation Report - ProfitPulse", "", "Synthetic data. All checks automated.", ""]
    lines.append("| Check | Status | Detail |")
    lines.append("|---|---|---|")
    for r in results:
        lines.append(f"| {r['check']} | {r['status']} | {r['detail']} |")
    lines.append("")
    lines.append(f"Total checks: {len(results)}")
    lines.append(f"Passed: {len(results) - len(failed)}")
    lines.append(f"Failed: {len(failed)}")
    with open(os.path.join(REPORTS, "data_validation_report.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print(f"\nReport written. Failed: {len(failed)}")
    if failed:
        sys.exit(1)


if __name__ == "__main__":
    main()
