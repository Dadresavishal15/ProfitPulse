import os, sys, pandas as pd
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "python"))
import validate_data as vd

def test_files_exist():
    for n in ["customers.csv","products.csv","orders.csv","order_items.csv"]:
        assert os.path.exists(os.path.join(ROOT, "data", "raw", n))

def test_no_duplicate_customer_ids():
    df = pd.read_csv(os.path.join(ROOT, "data", "raw", "customers.csv"))
    assert df["customer_id"].is_unique

def test_items_fk():
    items = pd.read_csv(os.path.join(ROOT, "data", "raw", "order_items.csv"))
    orders = pd.read_csv(os.path.join(ROOT, "data", "raw", "orders.csv"))
    assert items["order_id"].isin(orders["order_id"]).all()
