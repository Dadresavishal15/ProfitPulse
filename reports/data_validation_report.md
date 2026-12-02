# Data Validation Report - ProfitPulse

Synthetic data. All checks automated.

| Check | Status | Detail |
|---|---|---|
| Duplicate customers IDs | PASS | dup=0 |
| Duplicate products IDs | PASS | dup=0 |
| Duplicate orders IDs | PASS | dup=0 |
| Duplicate order_items IDs | PASS | dup=0 |
| Duplicate returns IDs | PASS | dup=0 |
| Duplicate campaigns IDs | PASS | dup=0 |
| Missing values customers | PASS | missing=0 |
| Missing values products | PASS | missing=0 |
| Missing values orders | PASS | missing=0 |
| Missing values order_items | PASS | missing=0 |
| Valid dates order_date | PASS |  |
| Valid dates signup_date | PASS |  |
| Negative quantities | PASS | min=1 |
| Negative unit_cost | PASS |  |
| Negative selling_price | PASS |  |
| Negative net_revenue | PASS | min=44.15 |
| net_revenue >= 0 | PASS | min=44.15 |
| gross_revenue calc | PASS |  |
| net_revenue calc | PASS |  |
| gross_profit calc | PASS |  |
| items->orders FK | PASS |  |
| items->products FK | PASS |  |
| orders->customers FK | PASS |  |
| returns->orders FK | PASS |  |
| returns->items FK | PASS |  |
| inventory->products FK | PASS |  |
| Order status values | PASS | <ArrowStringArray>
['Completed', 'Cancelled', 'Returned']
Length: 3, dtype: str |
| Product status values | PASS | <ArrowStringArray>
['Active', 'Slow-moving', 'Discontinued']
Length: 3, dtype: str |
| stockout_flag consistency | PASS |  |

Total checks: 29
Passed: 29
Failed: 0