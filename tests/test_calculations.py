import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "app"))
from utils.calculations import safe_div, kpis, action_priority
import pandas as pd

def test_safe_div():
    assert safe_div(10, 2) == 5
    assert safe_div(10, 0) == 0.0

def test_kpis_empty():
    o = pd.DataFrame(columns=["order_id","customer_id","order_date","order_status","sales_channel","city","total_order_value"])
    it = pd.DataFrame(columns=["order_item_id","order_id","product_id","quantity","unit_price","unit_cost","discount_amount","gross_revenue","net_revenue","gross_profit","returned_quantity"])
    k = kpis({}, o, it)
    assert k["revenue"] == 0
    assert k["total_orders"] == 0

def test_action_priority_empty():
    df = action_priority([])
    assert df.empty
