import os
from openpyxl import Workbook

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "data", "data_dictionary.xlsx")

def main():
    wb = Workbook()
    ws = wb.active
    ws.title = "Data Dictionary"
    ws.append(["Dataset", "Column", "Type", "Description"])
    rows = [
        ("customers", "customer_id", "string", "Unique customer id"),
        ("customers", "customer_name", "string", "Fictional name"),
        ("customers", "signup_date", "date", "Registration date"),
        ("customers", "city", "string", "City"),
        ("customers", "state", "string", "State"),
        ("customers", "customer_segment", "string", "Segment"),
        ("products", "product_id", "string", "Unique product id"),
        ("products", "category", "string", "Category"),
        ("products", "unit_cost", "float", "Cost per unit"),
        ("products", "selling_price", "float", "Selling price"),
        ("orders", "order_id", "string", "Unique order id"),
        ("orders", "customer_id", "string", "FK customer"),
        ("orders", "order_date", "date", "Order date"),
        ("orders", "order_status", "string", "Status"),
        ("orders", "sales_channel", "string", "Channel"),
        ("orders", "total_order_value", "float", "Order value"),
        ("order_items", "order_item_id", "string", "Unique item id"),
        ("order_items", "order_id", "string", "FK order"),
        ("order_items", "product_id", "string", "FK product"),
        ("order_items", "quantity", "int", "Units"),
        ("order_items", "discount_amount", "float", "Discount"),
        ("order_items", "gross_revenue", "float", "Gross revenue"),
        ("order_items", "net_revenue", "float", "Net revenue"),
        ("order_items", "gross_profit", "float", "Gross profit"),
        ("returns", "return_id", "string", "Unique return id"),
        ("returns", "return_reason", "string", "Reason"),
        ("returns", "refund_amount", "float", "Refund"),
        ("marketing_campaigns", "campaign_id", "string", "Campaign id"),
        ("marketing_campaigns", "marketing_spend", "float", "Spend"),
        ("marketing_campaigns", "conversions", "int", "Conversions"),
        ("inventory_snapshots", "snapshot_date", "date", "Snapshot date"),
        ("inventory_snapshots", "stock_quantity", "int", "Stock"),
        ("inventory_snapshots", "stockout_flag", "int", "Stockout flag"),
        ("operating_expenses", "expense_id", "string", "Expense id"),
        ("operating_expenses", "amount", "float", "Amount"),
    ]
    for r in rows:
        ws.append(list(r))
    wb.save(OUT)
    print("saved", OUT)

if __name__ == "__main__":
    main()
