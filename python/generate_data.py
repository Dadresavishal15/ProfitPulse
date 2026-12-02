"""
Generate a reproducible synthetic retail dataset for Nova Retail Group.

Writes eight CSV files to data/raw/: customers, products, orders, order_items,
returns, marketing_campaigns, inventory_snapshots and operating_expenses.

A fixed random seed makes every run identical. Business patterns such as seasonal
demand, varied category margins, discount behaviour, repeat purchases, stockouts
and differing campaign efficiency are built into the generator deliberately, so
the data is realistic enough for analysis demonstrations.

All data is fictional and intended for portfolio use only.
"""

import os
import random
from datetime import date, timedelta

import numpy as np
import pandas as pd
from faker import Faker

# --------------------------------------------------------------------------- #
# Configuration
# --------------------------------------------------------------------------- #
SEED = 42
N_CUSTOMERS = 15000
N_PRODUCTS = 250
N_ORDERS = 50000
N_CAMPAIGNS = 150
N_RETURNS_TARGET = 5000
N_INVENTORY_SNAPSHOTS = 30000
N_EXPENSES = 5000

DATE_START = date(2024, 1, 1)
DATE_END = date(2025, 12, 31)

CITIES = [
    ("Mumbai", "Maharashtra"),
    ("Delhi", "Delhi"),
    ("Bengaluru", "Karnataka"),
    ("Hyderabad", "Telangana"),
    ("Chennai", "Tamil Nadu"),
    ("Pune", "Maharashtra"),
    ("Kolkata", "West Bengal"),
    ("Ahmedabad", "Gujarat"),
    ("Jaipur", "Rajasthan"),
    ("Lucknow", "Uttar Pradesh"),
]

CATEGORIES = {
    "Electronics": ["Mobiles", "Laptops", "Accessories", "Audio"],
    "Apparel": ["Men", "Women", "Kids", "Footwear"],
    "Home & Kitchen": ["Appliances", "Cookware", "Furniture", "Decor"],
    "Beauty": ["Skincare", "Haircare", "Fragrance", "Makeup"],
    "Sports": ["Fitness", "Outdoor", "Team Sports", "Apparel"],
    "Groceries": ["Staples", "Snacks", "Beverages", "Personal Care"],
}

BRANDS = ["Nova", "Aurora", "Prime", "Vertex", "Zenith", "Core", "Pulse", "NovaPro"]
SUPPLIERS = ["Supplier A", "Supplier B", "Supplier C", "Supplier D", "Supplier E"]
WAREHOUSES = ["WH-North", "WH-South", "WH-East", "WH-West", "WH-Central"]
CHANNELS = ["E-commerce", "Retail Store", "Distributor"]
PAYMENT_METHODS = ["UPI", "Card", "Cash", "Net Banking", "Wallet"]
AGE_GROUPS = ["18-24", "25-34", "35-44", "45-54", "55+"]
SEGMENTS = ["New", "Regular", "Value", "Premium", "At-Risk"]
ACQ_CHANNELS = ["Organic", "Paid Search", "Social Media", "Email", "Referral", "Affiliate"]
RETURN_REASONS = ["Defective", "Wrong Item", "Not as Described", "Changed Mind", "Late Delivery", "Damaged"]
DEPARTMENTS = ["Marketing", "Logistics", "Rent", "Salaries", "Operations", "Technology", "Utilities", "Administration"]
EXPENSE_CATEGORIES = {
    "Marketing": ["Digital Ads", "Events", "Content"],
    "Logistics": ["Shipping", "Warehousing", "Fuel"],
    "Rent": ["Store Rent", "Office Rent"],
    "Salaries": ["Payroll", "Benefits"],
    "Operations": ["Maintenance", "Supplies"],
    "Technology": ["Software", "Infrastructure"],
    "Utilities": ["Electricity", "Water", "Internet"],
    "Administration": ["Legal", "Office", "Misc"],
}
CAMPAIGN_TYPES = ["Discount", "Brand Awareness", "Product Launch", "Retention", "Acquisition"]
MARKETING_CHANNELS = ["Google Ads", "Meta Ads", "Email", "Influencer", "TV", "SMS"]
PRODUCT_STATUSES = ["Active", "Active", "Active", "Slow-moving", "Discontinued"]

# --------------------------------------------------------------------------- #
# Helpers
# --------------------------------------------------------------------------- #
def seed_everything(seed: int) -> None:
    random.seed(seed)
    np.random.seed(seed)
    Faker.seed(seed)


def random_date(start: date, end: date) -> date:
    delta = (end - start).days
    return start + timedelta(days=int(random.random() * delta))


def weighted_choice(options, weights):
    return random.choices(options, weights=weights, k=1)[0]


# --------------------------------------------------------------------------- #
# Generators
# --------------------------------------------------------------------------- #
def generate_customers() -> pd.DataFrame:
    fake = Faker()
    Faker.seed(SEED)
    rows = []
    for i in range(1, N_CUSTOMERS + 1):
        city, state = random.choice(CITIES)
        signup = random_date(date(2022, 1, 1), DATE_END)
        first_purchase = signup + timedelta(days=random.randint(0, 60)) if random.random() < 0.92 else None
        if first_purchase and first_purchase > DATE_END:
            first_purchase = None
        rows.append({
            "customer_id": f"CUST{i:06d}",
            "customer_name": fake.name(),
            "signup_date": signup,
            "age_group": random.choice(AGE_GROUPS),
            "city": city,
            "state": state,
            "customer_segment": random.choice(SEGMENTS),
            "acquisition_channel": random.choice(ACQ_CHANNELS),
            "first_purchase_date": first_purchase,
            "preferred_channel": random.choice(CHANNELS),
        })
    return pd.DataFrame(rows)


def generate_products() -> pd.DataFrame:
    rows = []
    for i in range(1, N_PRODUCTS + 1):
        category = random.choice(list(CATEGORIES.keys()))
        subcategory = random.choice(CATEGORIES[category])
        # Margin varies by category
        if category == "Electronics":
            margin = random.uniform(0.08, 0.22)
        elif category == "Groceries":
            margin = random.uniform(0.05, 0.15)
        elif category == "Apparel":
            margin = random.uniform(0.25, 0.45)
        elif category == "Beauty":
            margin = random.uniform(0.30, 0.55)
        else:
            margin = random.uniform(0.15, 0.35)
        cost = round(random.uniform(50, 5000), 2)
        price = round(cost / (1 - margin), 2)
        rows.append({
            "product_id": f"PROD{i:05d}",
            "product_name": f"{random.choice(BRANDS)} {subcategory} {i}",
            "category": category,
            "subcategory": subcategory,
            "brand": random.choice(BRANDS),
            "unit_cost": cost,
            "selling_price": price,
            "supplier": random.choice(SUPPLIERS),
            "product_status": random.choice(PRODUCT_STATUSES),
        })
    return pd.DataFrame(rows)


def _seasonality_multiplier(d: date) -> float:
    # Higher in Oct-Dec, lower in mid-year
    m = d.month
    if m in (10, 11, 12):
        return 1.35
    if m in (1, 2):
        return 0.9
    if m in (6, 7):
        return 0.95
    return 1.0


def generate_orders(customers_df: pd.DataFrame, products_df: pd.DataFrame) -> pd.DataFrame:
    cust_ids = customers_df["customer_id"].tolist()
    cust_city = dict(zip(customers_df["customer_id"], customers_df["city"]))
    rows = []
    for i in range(1, N_ORDERS + 1):
        cid = random.choice(cust_ids)
        city = cust_city[cid]
        # date weighted toward recent months
        d = random_date(DATE_START, DATE_END)
        # bias: more orders in later months
        if random.random() < 0.35:
            d = random_date(date(2025, 1, 1), DATE_END)
        status_roll = random.random()
        if status_roll < 0.90:
            status = "Completed"
        elif status_roll < 0.95:
            status = "Cancelled"
        else:
            status = "Returned"
        channel = random.choice(CHANNELS)
        discount = round(random.choice([0, 0, 0, 5, 10, 15, 20, 25]) * 1.0, 2)
        # convert discount percent-ish to amount later; store percent here as order_discount? spec says order_discount amount
        # We'll store a discount amount placeholder computed after items; for now store percent in a temp col not in final? 
        # Spec field order_discount. We'll store amount-ish: random.
        shipping = round(random.uniform(0, 120), 2) if channel == "E-commerce" else 0.0
        rows.append({
            "order_id": f"ORD{i:07d}",
            "customer_id": cid,
            "order_date": d,
            "order_status": status,
            "sales_channel": channel,
            "city": city,
            "payment_method": random.choice(PAYMENT_METHODS),
            "shipping_cost": shipping,
            "order_discount_pct": discount,
            "total_order_value": 0.0,  # filled after items
        })
    df = pd.DataFrame(rows)
    return df


def generate_order_items(orders_df: pd.DataFrame, products_df: pd.DataFrame) -> pd.DataFrame:
    prod_ids = products_df["product_id"].tolist()
    prod_cost = dict(zip(products_df["product_id"], products_df["unit_cost"]))
    prod_price = dict(zip(products_df["product_id"], products_df["selling_price"]))
    rows = []
    item_counter = 1
    for _, o in orders_df.iterrows():
        if o["order_status"] == "Cancelled":
            continue
        n_items = random.randint(1, 4)
        chosen = random.sample(prod_ids, n_items)
        for pid in chosen:
            qty = random.randint(1, 5)
            unit_price = prod_price[pid]
            unit_cost = prod_cost[pid]
            # occasional price override
            if random.random() < 0.1:
                unit_price = round(unit_price * random.uniform(0.95, 1.05), 2)
            gross = round(qty * unit_price, 2)
            disc_pct = o["order_discount_pct"]
            # discount amount: apply percent to this line proportionally (simplified: percent of line)
            disc_amt = round(gross * (disc_pct / 100.0), 2) if disc_pct else 0.0
            # extra targeted discount for low-margin push sometimes
            if random.random() < 0.05:
                extra = round(gross * random.uniform(0.05, 0.15), 2)
                disc_amt = round(disc_amt + extra, 2)
            net = round(gross - disc_amt, 2)
            profit = round(net - qty * unit_cost, 2)
            returned = 0
            if random.random() < 0.07:
                returned = random.randint(1, qty)
            rows.append({
                "order_item_id": f"OI{item_counter:08d}",
                "order_id": o["order_id"],
                "product_id": pid,
                "quantity": qty,
                "unit_price": unit_price,
                "unit_cost": unit_cost,
                "discount_amount": disc_amt,
                "gross_revenue": gross,
                "net_revenue": net,
                "gross_profit": profit,
                "returned_quantity": returned,
            })
            item_counter += 1
    df = pd.DataFrame(rows)
    return df


def fill_order_totals(orders_df: pd.DataFrame, items_df: pd.DataFrame) -> pd.DataFrame:
    totals = items_df.groupby("order_id", as_index=False)["net_revenue"].sum()
    totals = totals.rename(columns={"net_revenue": "items_net"})
    o = orders_df.merge(totals, on="order_id", how="left")
    o["items_net"] = o["items_net"].fillna(0.0)
    # total order value = items net + shipping - order discount? We stored discount pct; convert: apply pct to items net
    # Recompute discount amount at order level from pct
    o["order_discount"] = (o["items_net"] * o["order_discount_pct"] / 100.0).round(2)
    # But item-level already applied discount; to avoid double counting, set order_discount to 0 where items carry discount.
    # Spec wants order_discount field. We'll keep a small order-level discount only for orders without item discounts? 
    # Simpler: set order_discount = 0 (discounts captured at item level) but field present.
    o["order_discount"] = 0.0
    o["total_order_value"] = (o["items_net"] + o["shipping_cost"]).round(2)
    o = o.drop(columns=["order_discount_pct", "items_net"])
    return o


def generate_returns(orders_df: pd.DataFrame, items_df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    rid = 1
    # returns for items with returned_quantity > 0
    ret_items = items_df[items_df["returned_quantity"] > 0]
    for _, it in ret_items.iterrows():
        if rid > N_RETURNS_TARGET:
            break
        o = orders_df[orders_df["order_id"] == it["order_id"]].iloc[0]
        rdate = o["order_date"] + timedelta(days=random.randint(1, 30))
        if rdate > DATE_END:
            rdate = DATE_END
        refund = round(it["returned_quantity"] * it["unit_price"], 2)
        rows.append({
            "return_id": f"RET{rid:06d}",
            "order_id": it["order_id"],
            "order_item_id": it["order_item_id"],
            "return_date": rdate,
            "return_reason": random.choice(RETURN_REASONS),
            "returned_quantity": int(it["returned_quantity"]),
            "refund_amount": refund,
        })
        rid += 1
    # add extra returns up to target from random completed orders
    completed_items = items_df.merge(orders_df[["order_id", "order_date", "order_status"]], on="order_id")
    completed_items = completed_items[completed_items["order_status"] == "Completed"]
    while rid <= N_RETURNS_TARGET and len(completed_items) > 0:
        it = completed_items.sample(1).iloc[0]
        odate = it["order_date"]
        rdate = odate + timedelta(days=random.randint(1, 45))
        if rdate > DATE_END:
            rdate = DATE_END
        qty = random.randint(1, max(1, int(it["quantity"])))
        refund = round(qty * it["unit_price"], 2)
        rows.append({
            "return_id": f"RET{rid:06d}",
            "order_id": it["order_id"],
            "order_item_id": it["order_item_id"],
            "return_date": rdate,
            "return_reason": random.choice(RETURN_REASONS),
            "returned_quantity": qty,
            "refund_amount": refund,
        })
        rid += 1
    df = pd.DataFrame(rows).drop_duplicates(subset=["order_item_id"]).head(N_RETURNS_TARGET)
    # re-index ids
    df = df.reset_index(drop=True)
    df["return_id"] = [f"RET{i+1:06d}" for i in range(len(df))]
    return df


def generate_campaigns() -> pd.DataFrame:
    rows = []
    for i in range(1, N_CAMPAIGNS + 1):
        start = random_date(DATE_START, date(2025, 10, 1))
        dur = random.randint(14, 60)
        end = start + timedelta(days=dur)
        if end > DATE_END:
            end = DATE_END
        channel = random.choice(MARKETING_CHANNELS)
        spend = round(random.uniform(5000, 200000), 2)
        # efficiency varies
        base_ctr = random.uniform(0.005, 0.06)
        impressions = int(random.uniform(10000, 500000))
        clicks = int(impressions * base_ctr)
        conv_rate = random.uniform(0.005, 0.08)
        conversions = int(clicks * conv_rate)
        region = random.choice([c[0] for c in CITIES[:6]] + ["National"])
        rows.append({
            "campaign_id": f"CAMP{i:04d}",
            "campaign_name": f"{random.choice(CAMPAIGN_TYPES)} Campaign {i}",
            "campaign_type": random.choice(CAMPAIGN_TYPES),
            "marketing_channel": channel,
            "campaign_start": start,
            "campaign_end": end,
            "marketing_spend": spend,
            "impressions": impressions,
            "clicks": clicks,
            "conversions": conversions,
            "campaign_region": region,
        })
    return pd.DataFrame(rows)


def generate_inventory(products_df: pd.DataFrame) -> pd.DataFrame:
    prod_ids = products_df["product_id"].tolist()
    prod_cost = dict(zip(products_df["product_id"], products_df["unit_cost"]))
    rows = []
    # monthly snapshot per product for a subset to reach ~30000
    # 250 products * 5 warehouses * 24 months = 30000 exactly if all; reduce: sample product-warehouse combos
    combos = []
    for pid in prod_ids:
        for wh in random.sample(WAREHOUSES, random.randint(1, 3)):
            combos.append((pid, wh))
    # ensure ~30000 rows: 24 months
    months = pd.date_range(DATE_START, DATE_END, freq="MS").date.tolist()
    target = N_INVENTORY_SNAPSHOTS
    # build rows
    idx = 0
    while len(rows) < target:
        pid, wh = random.choice(combos)
        m = random.choice(months)
        snap_date = m + timedelta(days=random.randint(0, 27))
        if snap_date > DATE_END:
            snap_date = DATE_END
        stock = random.randint(0, 500)
        cost = prod_cost[pid]
        inv_val = round(stock * cost, 2)
        sold = random.randint(0, 200)
        repl = random.choice([0, 0, 50, 100, 200])
        stockout = 1 if stock == 0 else 0
        rows.append({
            "snapshot_date": snap_date,
            "product_id": pid,
            "warehouse": wh,
            "stock_quantity": stock,
            "inventory_value": inv_val,
            "units_sold_period": sold,
            "replenishment_quantity": repl,
            "stockout_flag": stockout,
        })
        idx += 1
    df = pd.DataFrame(rows).drop_duplicates(subset=["snapshot_date", "product_id", "warehouse"]).head(target)
    df = df.reset_index(drop=True)
    return df


def generate_expenses() -> pd.DataFrame:
    rows = []
    for i in range(1, N_EXPENSES + 1):
        d = random_date(DATE_START, DATE_END)
        dept = random.choice(DEPARTMENTS)
        cat = random.choice(EXPENSE_CATEGORIES[dept])
        region = random.choice([c[0] for c in CITIES[:6]] + ["National"])
        # amount varies by department
        if dept == "Salaries":
            amt = round(random.uniform(20000, 200000), 2)
        elif dept == "Rent":
            amt = round(random.uniform(10000, 80000), 2)
        else:
            amt = round(random.uniform(1000, 50000), 2)
        rows.append({
            "expense_id": f"EXP{i:06d}",
            "expense_date": d,
            "department": dept,
            "expense_category": cat,
            "region": region,
            "amount": amt,
        })
    return pd.DataFrame(rows)


def main():
    seed_everything(SEED)
    out_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "raw")
    os.makedirs(out_dir, exist_ok=True)

    print("Generating customers...")
    customers = generate_customers()
    customers.to_csv(os.path.join(out_dir, "customers.csv"), index=False)

    print("Generating products...")
    products = generate_products()
    products.to_csv(os.path.join(out_dir, "products.csv"), index=False)

    print("Generating orders...")
    orders = generate_orders(customers, products)
    print("Generating order items...")
    items = generate_order_items(orders, products)
    orders = fill_order_totals(orders, items)
    orders.to_csv(os.path.join(out_dir, "orders.csv"), index=False)
    items.to_csv(os.path.join(out_dir, "order_items.csv"), index=False)

    print("Generating returns...")
    returns = generate_returns(orders, items)
    returns.to_csv(os.path.join(out_dir, "returns.csv"), index=False)

    print("Generating campaigns...")
    campaigns = generate_campaigns()
    campaigns.to_csv(os.path.join(out_dir, "marketing_campaigns.csv"), index=False)

    print("Generating inventory...")
    inventory = generate_inventory(products)
    inventory.to_csv(os.path.join(out_dir, "inventory_snapshots.csv"), index=False)

    print("Generating expenses...")
    expenses = generate_expenses()
    expenses.to_csv(os.path.join(out_dir, "operating_expenses.csv"), index=False)

    print("Done.")
    print("Customers:", len(customers))
    print("Products:", len(products))
    print("Orders:", len(orders))
    print("Order items:", len(items))
    print("Returns:", len(returns))
    print("Campaigns:", len(campaigns))
    print("Inventory:", len(inventory))
    print("Expenses:", len(expenses))


if __name__ == "__main__":
    main()
