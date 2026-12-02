"""
Create the ProfitPulse_MIS.xlsx workbook from processed data.

The workbook contains a cover, executive summary, raw data sheets, KPI
calculations, analysis sheets, a monthly MIS and a business action tracker.
openpyxl is used for writing sheets, formulas, formatting and charts.
"""

import os
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.chart import BarChart, LineChart, Reference

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROC = os.path.join(ROOT, "data", "processed")
OUT = os.path.join(ROOT, "excel", "ProfitPulse_MIS.xlsx")

NAVY = "1F3864"
BLUE = "2E5C8A"
GREY = "F2F2F2"
GREEN = "2E7D32"
RED = "C62828"

thin = Side(style="thin", color="BFBFBF")
BORDER = Border(left=thin, right=thin, top=thin, bottom=thin)


def style_header(ws, row=1):
    for c in ws[row]:
        c.font = Font(bold=True, color="FFFFFF")
        c.fill = PatternFill("solid", fgColor=NAVY)
        c.alignment = Alignment(horizontal="center", vertical="center")
        c.border = BORDER


def set_widths(ws, widths):
    for col, w in widths.items():
        ws.column_dimensions[col].width = w


def write_df(ws, df, start_row=1, start_col=1, header=True):
    if header:
        for j, col in enumerate(df.columns, start=start_col):
            ws.cell(row=start_row, column=j, value=col)
        style_header(ws, start_row)
        r = start_row + 1
    else:
        r = start_row
    for _, row in df.iterrows():
        for j, v in enumerate(row, start=start_col):
            ws.cell(row=r, column=j, value=v)
        r += 1
    return r


def make_table(ws, min_row, max_row, min_col, max_col, name):
    from openpyxl.worksheet.table import Table, TableStyleInfo
    tab = Table(displayName=name, ref=f"{get_column_letter(min_col)}{min_row}:{get_column_letter(max_col)}{max_row}")
    style = TableStyleInfo(name="TableStyleMedium2", showFirstColumn=False, showLastColumn=False,
                           showRowStripes=True, showColumnStripes=False)
    tab.tableStyleInfo = style
    ws.add_table(tab)


def load(name):
    return pd.read_csv(os.path.join(PROC, name))


def main():
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    wb = Workbook()

    customers = load("customers.csv")
    products = load("products.csv")
    orders = load("orders.csv")
    items = load("order_items.csv")
    returns = load("returns.csv")
    campaigns = load("marketing_campaigns.csv")
    inventory = load("inventory_snapshots.csv")
    expenses = load("operating_expenses.csv")

    # ---- Cover ----
    ws = wb.active
    ws.title = "Cover"
    ws["A1"] = "ProfitPulse MIS"
    ws["A1"].font = Font(size=24, bold=True, color=NAVY)
    ws["A2"] = "Business Performance & Profitability Intelligence"
    ws["A2"].font = Font(size=14, color=BLUE)
    ws["A4"] = "Company: Nova Retail Group (fictional)"
    ws["A5"] = "Data: Synthetic data for demonstration purposes"
    ws["A6"] = "Currency: INR"
    ws["A7"] = "Period: 2024-2025 (24 months)"
    ws["A9"] = "Sheets:"
    sheets_list = ["Executive Summary", "KPI Calculations", "Product Analysis", "Customer Analysis",
                   "Marketing Analysis", "Inventory Analysis", "Monthly MIS", "Business Action Tracker"]
    for i, s in enumerate(sheets_list, start=10):
        ws.cell(row=i, column=1, value=f"- {s}")
    set_widths(ws, {"A": 60})

    # ---- Raw sheets ----
    raw_map = [
        ("Raw Orders", orders, 20000),
        ("Raw Order Items", items, 20000),
        ("Raw Products", products, None),
        ("Raw Customers", customers, 20000),
        ("Raw Marketing", campaigns, None),
        ("Raw Returns", returns, None),
        ("Raw Inventory", inventory, 20000),
        ("Raw Expenses", expenses, None),
    ]
    for title, df, cap in raw_map:
        w = wb.create_sheet(title)
        d = df.head(cap) if cap else df
        write_df(w, d)
        w.freeze_panes = "A2"
        w.auto_filter.ref = f"A1:{get_column_letter(len(d.columns))}{len(d)+1}"
        set_widths(w, {get_column_letter(i+1): 16 for i in range(len(d.columns))})

    # ---- KPI Calculations ----
    kc = wb.create_sheet("KPI Calculations")
    kc["A1"] = "KPI Calculations"
    kc["A1"].font = Font(size=16, bold=True, color=NAVY)
    kpis = [
        ("Total Revenue", "=SUM('Raw Order Items'!I2:I20001)", "INR"),
        ("Gross Profit", "=SUM('Raw Order Items'!K2:K20001)", "INR"),
        ("Total Orders", "=COUNTA('Raw Orders'!A2:A20001)", "count"),
        ("Total Quantity Sold", "=SUM('Raw Order Items'!D2:D20001)", "units"),
        ("Total Returns", "=SUM('Raw Returns'!F2:F5001)", "units"),
        ("Total Marketing Spend", "=SUM('Raw Marketing'!G2:G151)", "INR"),
        ("Total Expenses", "=SUM('Raw Expenses'!F2:F5001)", "INR"),
    ]
    kc.append(["KPI", "Value", "Unit"])
    style_header(kc, kc.max_row)
    for name, formula, unit in kpis:
        kc.append([name, formula, unit])
    # format value column
    for r in range(3, 3 + len(kpis)):
        kc.cell(row=r, column=2).number_format = '#,##0.00'
    set_widths(kc, {"A": 30, "B": 18, "C": 10})

    # ---- Executive Summary ----
    es = wb.create_sheet("Executive Summary")
    es["A1"] = "Executive Summary"
    es["A1"].font = Font(size=16, bold=True, color=NAVY)
    es.append(["Metric", "Value"])
    style_header(es, es.max_row)
    es.append(["Total Revenue", "='KPI Calculations'!B3"])
    es.append(["Gross Profit", "='KPI Calculations'!B4"])
    es.append(["Total Orders", "='KPI Calculations'!B5"])
    es.append(["Total Quantity Sold", "='KPI Calculations'!B6"])
    es.append(["Total Returns", "='KPI Calculations'!B7"])
    es.append(["Total Marketing Spend", "='KPI Calculations'!B8"])
    es.append(["Total Expenses", "='KPI Calculations'!B9"])
    # Gross Margin %
    es.append(["Gross Margin %", "=B3/B4*0"])  # placeholder fix below
    # fix: compute margin as profit/revenue
    es.cell(row=es.max_row, column=2, value="='KPI Calculations'!B4/'KPI Calculations'!B3")
    for r in range(3, 12):
        c = es.cell(row=r, column=2)
        if r in (3, 4, 7, 8):
            c.number_format = '#,##0.00'
        elif r == 11:
            c.number_format = '0.0%'
    set_widths(es, {"A": 30, "B": 18})

    # ---- Product Analysis ----
    pa = wb.create_sheet("Product Analysis")
    pa["A1"] = "Product Analysis (top 20 by revenue)"
    pa["A1"].font = Font(size=14, bold=True, color=NAVY)
    prod_summary = items.groupby("product_id").agg(
        revenue=("net_revenue", "sum"), profit=("gross_profit", "sum"), qty=("quantity", "sum")
    ).reset_index()
    prod_summary = prod_summary.merge(products[["product_id", "product_name", "category"]], on="product_id")
    prod_summary["margin"] = prod_summary["profit"] / prod_summary["revenue"]
    prod_summary = prod_summary.sort_values("revenue", ascending=False).head(20)
    write_df(pa, prod_summary[["product_name", "category", "revenue", "profit", "qty", "margin"]], start_row=3)
    # format
    for r in range(4, 4 + len(prod_summary)):
        pa.cell(row=r, column=3).number_format = '#,##0.00'
        pa.cell(row=r, column=4).number_format = '#,##0.00'
        pa.cell(row=r, column=6).number_format = '0.0%'
    set_widths(pa, {"A": 30, "B": 16, "C": 14, "D": 14, "E": 10, "F": 10})

    # ---- Customer Analysis ----
    ca = wb.create_sheet("Customer Analysis")
    ca["A1"] = "Customer Analysis (top 20 by revenue)"
    ca["A1"].font = Font(size=14, bold=True, color=NAVY)
    cust_summary = orders[orders["order_status"] == "Completed"].groupby("customer_id").agg(
        orders=("order_id", "nunique"), revenue=("total_order_value", "sum")
    ).reset_index()
    cust_summary = cust_summary.merge(customers[["customer_id", "customer_segment", "city"]], on="customer_id")
    cust_summary = cust_summary.sort_values("revenue", ascending=False).head(20)
    write_df(ca, cust_summary[["customer_id", "customer_segment", "city", "orders", "revenue"]], start_row=3)
    for r in range(4, 4 + len(cust_summary)):
        ca.cell(row=r, column=5).number_format = '#,##0.00'
    set_widths(ca, {"A": 16, "B": 16, "C": 16, "D": 10, "E": 14})

    # ---- Marketing Analysis ----
    ma = wb.create_sheet("Marketing Analysis")
    ma["A1"] = "Marketing Analysis"
    ma["A1"].font = Font(size=14, bold=True, color=NAVY)
    camps = campaigns.copy()
    camps["conversion_rate"] = camps["conversions"] / camps["clicks"].replace(0, 1)
    camps["cpa"] = camps["marketing_spend"] / camps["conversions"].replace(0, 1)
    write_df(ma, camps[["campaign_id", "campaign_name", "marketing_channel", "marketing_spend",
                        "impressions", "clicks", "conversions", "conversion_rate", "cpa"]].head(30), start_row=3)
    set_widths(ma, {"A": 12, "B": 26, "C": 16, "D": 14, "E": 12, "F": 10, "G": 12, "H": 14, "I": 12})

    # ---- Inventory Analysis ----
    ia = wb.create_sheet("Inventory Analysis")
    ia["A1"] = "Inventory Analysis (slow-moving: low units sold)"
    ia["A1"].font = Font(size=14, bold=True, color=NAVY)
    inv_summary = inventory.groupby("product_id").agg(
        stock=("stock_quantity", "mean"), sold=("units_sold_period", "sum"),
        stockouts=("stockout_flag", "sum"), snaps=("snapshot_date", "count")
    ).reset_index()
    inv_summary["stockout_rate"] = inv_summary["stockouts"] / inv_summary["snaps"]
    inv_summary = inv_summary.sort_values("sold").head(20)
    inv_summary = inv_summary.merge(products[["product_id", "product_name", "category"]], on="product_id")
    write_df(ia, inv_summary[["product_name", "category", "stock", "sold", "stockouts", "stockout_rate"]], start_row=3)
    set_widths(ia, {"A": 30, "B": 16, "C": 10, "D": 10, "E": 10, "F": 12})

    # ---- Monthly MIS ----
    mm = wb.create_sheet("Monthly MIS")
    mm["A1"] = "Monthly MIS"
    mm["A1"].font = Font(size=14, bold=True, color=NAVY)
    orders["order_date"] = pd.to_datetime(orders["order_date"])
    monthly = orders[orders["order_status"] == "Completed"].copy()
    monthly["month"] = monthly["order_date"].dt.to_period("M").astype(str)
    agg = monthly.groupby("month").agg(revenue=("total_order_value", "sum"), orders=("order_id", "nunique")).reset_index()
    # profit from items
    items2 = items.copy()
    items2 = items2.merge(orders[["order_id", "order_date", "order_status"]], on="order_id")
    items2 = items2[items2["order_status"] == "Completed"]
    items2["month"] = pd.to_datetime(items2["order_date"]).dt.to_period("M").astype(str)
    prof = items2.groupby("month").agg(profit=("gross_profit", "sum")).reset_index()
    agg = agg.merge(prof, on="month", how="left")
    agg["margin"] = agg["profit"] / agg["revenue"]
    write_df(mm, agg, start_row=3)
    for r in range(4, 4 + len(agg)):
        mm.cell(row=r, column=2).number_format = '#,##0.00'
        mm.cell(row=r, column=4).number_format = '#,##0.00'
        mm.cell(row=r, column=5).number_format = '0.0%'
    set_widths(mm, {"A": 12, "B": 14, "C": 10, "D": 14, "E": 10})

    # Chart on Monthly MIS
    chart = LineChart()
    chart.title = "Revenue & Profit Trend"
    data = Reference(mm, min_col=2, max_col=4, min_row=3, max_row=3 + len(agg))
    cats = Reference(mm, min_col=1, min_row=4, max_row=3 + len(agg))
    chart.add_data(data, titles_from_data=True)
    chart.set_categories(cats)
    mm.add_chart(chart, "G3")

    # ---- Business Action Tracker ----
    at = wb.create_sheet("Business Action Tracker")
    at["A1"] = "Business Action Tracker"
    at["A1"].font = Font(size=14, bold=True, color=NAVY)
    cols = ["Issue", "Recommended Action", "Expected Benefit", "Priority", "Department", "Status", "Notes"]
    for j, c in enumerate(cols, start=1):
        at.cell(row=3, column=j, value=c)
    style_header(at, 3)
    sample_actions = [
        ("Low-margin Electronics", "Renegotiate supplier costs / adjust pricing", "Improve margin 3-5%", "High", "Procurement", "Open", ""),
        ("Excessive discounts in Apparel", "Cap discounts at 15%", "Protect margin", "High", "Sales", "Open", ""),
        ("High returns in Beauty", "Improve product descriptions", "Reduce returns 2%", "Medium", "Product", "Open", ""),
        ("Slow-moving inventory", "Run clearance promotion", "Free working capital", "Medium", "Operations", "Open", ""),
        ("At-risk customers", "Re-engagement campaign", "Recover revenue", "High", "Marketing", "Open", ""),
    ]
    r = 4
    for a in sample_actions:
        for j, v in enumerate(a, start=1):
            at.cell(row=r, column=j, value=v)
        r += 1
    set_widths(at, {"A": 28, "B": 34, "C": 24, "D": 10, "E": 14, "F": 10, "G": 16})

    # Reorder sheets: Cover first
    wb.move_sheet("Cover", -(wb.sheetnames.index("Cover")))
    wb.save(OUT)
    print("Saved", OUT)


if __name__ == "__main__":
    main()
