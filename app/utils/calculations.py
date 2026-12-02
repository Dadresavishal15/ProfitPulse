"""Core calculations, insights, actions and forecasting for ProfitPulse."""

import numpy as np
import pandas as pd


def safe_div(a, b):
    if b is None or (isinstance(b, (int, float)) and b == 0):
        return 0.0
    try:
        if pd.isna(b) or b == 0:
            return 0.0
    except Exception:
        pass
    return a / b


def kpis(data, orders_f, items_f):
    """Compute KPI dict from filtered orders/items."""
    revenue = float(items_f["net_revenue"].sum()) if len(items_f) else 0.0
    cogs = float((items_f["quantity"] * items_f["unit_cost"]).sum()) if len(items_f) else 0.0
    gross_profit = revenue - cogs
    gross_margin = safe_div(gross_profit, revenue)
    total_orders = int(orders_f["order_id"].nunique()) if len(orders_f) else 0
    total_qty = int(items_f["quantity"].sum()) if len(items_f) else 0
    aov = safe_div(revenue, total_orders)
    total_customers = int(orders_f["customer_id"].nunique()) if len(orders_f) else 0
    discount = float(items_f["discount_amount"].sum()) if len(items_f) else 0.0
    returned_qty = int(items_f["returned_quantity"].sum()) if "returned_quantity" in items_f else 0
    return_rate = safe_div(returned_qty, total_qty)
    return {
        "revenue": revenue,
        "cogs": cogs,
        "gross_profit": gross_profit,
        "gross_margin": gross_margin,
        "total_orders": total_orders,
        "total_qty": total_qty,
        "aov": aov,
        "total_customers": total_customers,
        "discount": discount,
        "returned_qty": returned_qty,
        "return_rate": return_rate,
    }


def monthly_series(orders, items):
    o = orders.copy()
    o["order_date"] = pd.to_datetime(o["order_date"])
    o["month"] = o["order_date"].dt.to_period("M").astype(str)
    completed = o[o["order_status"] == "Completed"]
    rev = completed.groupby("month")["total_order_value"].sum()
    # profit
    it = items.copy()
    it = it.merge(orders[["order_id", "order_date", "order_status"]], on="order_id", how="left")
    it = it[it["order_status"] == "Completed"]
    it["month"] = pd.to_datetime(it["order_date"]).dt.to_period("M").astype(str)
    prof = it.groupby("month")["gross_profit"].sum()
    df = pd.DataFrame({"revenue": rev, "profit": prof}).fillna(0).sort_index()
    df.index.name = "month"
    return df.reset_index()


def rfm_segments(customers, orders):
    o = orders[orders["order_status"] == "Completed"].copy()
    o["order_date"] = pd.to_datetime(o["order_date"])
    max_date = o["order_date"].max()
    agg = o.groupby("customer_id").agg(
        recency=("order_date", lambda x: (max_date - x.max()).days),
        frequency=("order_id", "nunique"),
        monetary=("total_order_value", "sum"),
    ).reset_index()
    # score 1-5
    for col in ["recency"]:
        agg[col + "_score"] = pd.qcut(agg[col].rank(method="first"), 5, labels=[5, 4, 3, 2, 1]).astype(int)
    for col in ["frequency", "monetary"]:
        agg[col + "_score"] = pd.qcut(agg[col].rank(method="first"), 5, labels=[1, 2, 3, 4, 5]).astype(int)
    agg["rfm_score"] = agg["recency_score"] + agg["frequency_score"] + agg["monetary_score"]

    def seg(row):
        if row["rfm_score"] >= 13:
            return "Champions"
        if row["rfm_score"] >= 10:
            return "Loyal"
        if row["recency_score"] <= 2:
            return "At-Risk"
        if row["frequency_score"] <= 2:
            return "New / Occasional"
        return "Potential"

    agg["segment"] = agg.apply(seg, axis=1)
    return agg


def build_insights(data, orders_f, items_f, filters):
    """Generate insights from actual data. Returns list of dicts."""
    insights = []
    orders = orders_f.copy()
    items = items_f.copy()
    products = data["products"]
    customers = data["customers"]

    # 1. Revenue increased while margin declined (overall vs previous period)
    ms = monthly_series(orders, items)
    if len(ms) >= 4:
        last = ms.iloc[-1]
        prev = ms.iloc[-2]
        if last["revenue"] > prev["revenue"] and (last["profit"] / max(last["revenue"], 1)) < (prev["profit"] / max(prev["revenue"], 1)):
            margin_drop = (prev["profit"] / max(prev["revenue"], 1)) - (last["profit"] / max(last["revenue"], 1))
            insights.append({
                "id": "INS001", "title": "Revenue up but margin down",
                "category": "Profitability", "severity": "High",
                "metric": "Gross Margin %",
                "current": round(last["profit"] / max(last["revenue"], 1) * 100, 2),
                "comparison": round(prev["profit"] / max(prev["revenue"], 1) * 100, 2),
                "financial_impact": round((prev["profit"] / max(prev["revenue"], 1) - last["profit"] / max(last["revenue"], 1)) * last["revenue"], 2),
                "recommended_action": "Review discounting and product mix; focus on high-margin SKUs.",
                "priority": "High",
            })

    # 2. High revenue low profit products
    prod = items.groupby("product_id").agg(rev=("net_revenue", "sum"), prof=("gross_profit", "sum")).reset_index()
    prod = prod.merge(products[["product_id", "product_name", "category"]], on="product_id")
    if len(prod):
        threshold_rev = prod["rev"].quantile(0.75)
        low_margin = prod[(prod["rev"] >= threshold_rev) & (prod["prof"] / prod["rev"].replace(0, np.nan) < 0.15)]
        for _, r in low_margin.head(5).iterrows():
            insights.append({
                "id": f"INS_PROD_{r['product_id']}", "title": f"High revenue, low margin: {r['product_name']}",
                "category": "Product", "severity": "High",
                "metric": "Gross Margin %",
                "current": round(r["prof"] / max(r["rev"], 1) * 100, 2),
                "comparison": 15.0,
                "financial_impact": round(r["rev"] * 0.1, 2),
                "recommended_action": "Reprice or renegotiate cost; consider discontinuing if no improvement.",
                "priority": "High",
            })

    # 3. Excessive discounting
    if len(items):
        disc_rate = items["discount_amount"].sum() / max(items["gross_revenue"].sum(), 1)
        if disc_rate > 0.08:
            insights.append({
                "id": "INS_DISC", "title": "Discounts are eroding revenue",
                "category": "Pricing", "severity": "High",
                "metric": "Discount % of Gross Revenue",
                "current": round(disc_rate * 100, 2),
                "comparison": 5.0,
                "financial_impact": round(items["discount_amount"].sum() * 0.3, 2),
                "recommended_action": "Cap discounts at category-level thresholds and require approval.",
                "priority": "High",
            })

    # 4. High return categories
    if len(items):
        ret = items.copy()
        ret["return_rate"] = ret["returned_quantity"] / ret["quantity"].replace(0, np.nan)
        cat_ret = ret.groupby(items["product_id"].map(products.set_index("product_id")["category"])).agg(
            returned=("returned_quantity", "sum"), sold=("quantity", "sum")
        )
        cat_ret["rate"] = cat_ret["returned"] / cat_ret["sold"].replace(0, np.nan)
        for cat, row in cat_ret.iterrows():
            if pd.notna(row["rate"]) and row["rate"] > 0.1:
                insights.append({
                    "id": f"INS_RET_{cat}", "title": f"High return rate in {cat}",
                    "category": "Returns", "severity": "Medium",
                    "metric": "Return Rate",
                    "current": round(row["rate"] * 100, 2),
                    "comparison": 5.0,
                    "financial_impact": round(row["returned"] * 500, 2),
                    "recommended_action": "Improve QC and product descriptions for this category.",
                    "priority": "Medium",
                })

    # 5. At-risk customers
    try:
        rfm = rfm_segments(customers, orders)
        at_risk = rfm[rfm["segment"] == "At-Risk"]
        if len(at_risk) > 0:
            insights.append({
                "id": "INS_CUST", "title": "Customers becoming inactive",
                "category": "Customer", "severity": "Medium",
                "metric": "At-Risk Customers",
                "current": int(len(at_risk)),
                "comparison": 0,
                "financial_impact": round(at_risk["monetary"].sum() * 0.2, 2),
                "recommended_action": "Launch re-engagement and win-back campaigns.",
                "priority": "Medium",
            })
    except Exception:
        pass

    # 6. Slow-moving inventory
    if len(data["inventory"]):
        inv = data["inventory"]
        slow = inv.groupby("product_id")["units_sold_period"].sum()
        slow_products = slow[slow < 20]
        if len(slow_products) > 0:
            insights.append({
                "id": "INS_INV", "title": "Slow-moving inventory detected",
                "category": "Inventory", "severity": "Medium",
                "metric": "Slow-Moving Products",
                "current": int(len(slow_products)),
                "comparison": 0,
                "financial_impact": round(len(slow_products) * 10000, 2),
                "recommended_action": "Run clearance promotions and reduce replenishment.",
                "priority": "Medium",
            })

    # 7. Poor marketing campaigns (high spend, low conversions)
    if len(data["campaigns"]):
        c = data["campaigns"].copy()
        c["cpa"] = c["marketing_spend"] / c["conversions"].replace(0, np.nan)
        poor = c[(c["marketing_spend"] > c["marketing_spend"].median()) & (c["conversions"] < c["conversions"].median())]
        if len(poor) > 0:
            insights.append({
                "id": "INS_MKT", "title": "Marketing spend with weak conversion",
                "category": "Marketing", "severity": "High",
                "metric": "Poor Campaigns",
                "current": int(len(poor)),
                "comparison": 0,
                "financial_impact": round(poor["marketing_spend"].sum() * 0.4, 2),
                "recommended_action": "Pause low-conversion campaigns and reallocate budget.",
                "priority": "High",
            })

    # 8. Stockouts
    if len(data["inventory"]):
        inv = data["inventory"]
        stockout_rate = inv["stockout_flag"].mean()
        if stockout_rate > 0.05:
            insights.append({
                "id": "INS_STOCK", "title": "Stockouts affecting availability",
                "category": "Inventory", "severity": "High",
                "metric": "Stockout Rate",
                "current": round(stockout_rate * 100, 2),
                "comparison": 5.0,
                "financial_impact": round(stockout_rate * 100000, 2),
                "recommended_action": "Improve replenishment for fast-moving SKUs.",
                "priority": "High",
            })

    # 9. Regional profit decline (if multiple regions)
    # 10. Operating expenses growing faster than revenue
    if len(data["expenses"]):
        exp = data["expenses"].copy()
        exp["month"] = pd.to_datetime(exp["expense_date"]).dt.to_period("M").astype(str)
        exp_m = exp.groupby("month")["amount"].sum()
        if len(exp_m) >= 2 and len(ms) >= 2:
            rev_growth = (ms.iloc[-1]["revenue"] - ms.iloc[-2]["revenue"]) / max(ms.iloc[-2]["revenue"], 1)
            exp_growth = (exp_m.iloc[-1] - exp_m.iloc[-2]) / max(exp_m.iloc[-2], 1)
            if exp_growth > rev_growth + 0.05:
                insights.append({
                    "id": "INS_EXP", "title": "Operating expenses growing faster than revenue",
                    "category": "Cost", "severity": "Medium",
                    "metric": "Expense Growth vs Revenue Growth",
                    "current": round(exp_growth * 100, 2),
                    "comparison": round(rev_growth * 100, 2),
                    "financial_impact": round((exp_m.iloc[-1] - exp_m.iloc[-2]), 2),
                    "recommended_action": "Review discretionary spend and headcount.",
                    "priority": "Medium",
                })

    return insights


def action_priority(insights):
    """Score and classify actions."""
    rows = []
    for ins in insights:
        impact = abs(ins.get("financial_impact", 0))
        # normalize impact 0-100 based on 1e6
        impact_score = min(100, impact / 10000 * 10)
        sev = ins.get("severity", "Medium")
        urgency = {"Critical": 100, "High": 75, "Medium": 50, "Low": 25}.get(sev, 50)
        confidence = 70
        effort = 40
        score = 0.45 * impact_score + 0.25 * urgency + 0.2 * confidence + 0.1 * (100 - effort)
        if score >= 80:
            prio = "Critical"
        elif score >= 65:
            prio = "High"
        elif score >= 45:
            prio = "Medium"
        else:
            prio = "Low"
        rows.append({
            "issue": ins["title"],
            "recommended_action": ins["recommended_action"],
            "expected_benefit": ins.get("financial_impact", 0),
            "priority": prio,
            "priority_score": round(score, 1),
            "department": "Analytics",
            "status": "Open",
            "notes": ins.get("category", ""),
        })
    df = pd.DataFrame(rows)
    if len(df):
        df = df.sort_values("priority_score", ascending=False).reset_index(drop=True)
    return df


def forecast_monthly(ms, periods=6):
    """Simple forecast: trend + seasonal naive."""
    df = ms.copy()
    df["month"] = df["month"].astype(str)
    # moving average of last 3
    hist = df["revenue"].values.astype(float)
    if len(hist) < 3:
        return df, None
    last3 = hist[-3:].mean()
    # seasonal: same month last year if available
    # build future months
    last_month = pd.Period(df["month"].iloc[-1], freq="M")
    future_months = [(last_month + i).strftime("%Y-%m") for i in range(1, periods + 1)]
    # growth assumption
    growth = 0.02
    if len(hist) >= 2:
        growth = (hist[-1] - hist[0]) / max(len(hist), 1) / max(hist[0], 1)
        growth = max(-0.05, min(0.1, growth))
    base = hist[-1]
    cons, exp, opt = [], [], []
    for i in range(1, periods + 1):
        val = base * (1 + growth) ** i
        cons.append(val * 0.9)
        exp.append(val)
        opt.append(val * 1.1)
    fc = pd.DataFrame({
        "month": future_months,
        "conservative": cons,
        "expected": exp,
        "optimistic": opt,
    })
    return df, fc
