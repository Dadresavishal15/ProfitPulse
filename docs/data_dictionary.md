# Data Dictionary - ProfitPulse

## customers

| Column | Type | Description |
|---|---|---|
| customer_id | string | Unique customer identifier (CUST000001) |
| customer_name | string | Fictional customer name |
| signup_date | date | Registration date |
| age_group | string | Age band |
| city | string | City |
| state | string | State |
| customer_segment | string | Value / Regular / New / At-Risk |
| acquisition_channel | string | Channel that acquired the customer |
| first_purchase_date | date | First order date |
| preferred_channel | string | Preferred sales channel |

## products

| Column | Type | Description |
|---|---|---|
| product_id | string | Unique product identifier (PROD00001) |
| product_name | string | Product name |
| category | string | Product category |
| subcategory | string | Product subcategory |
| brand | string | Brand |
| unit_cost | float | Cost per unit (INR) |
| selling_price | float | Selling price per unit (INR) |
| supplier | string | Supplier |
| product_status | string | Active / Discontinued / Slow-moving |

## orders

| Column | Type | Description |
|---|---|---|
| order_id | string | Unique order identifier |
| customer_id | string | FK to customers |
| order_date | date | Order date |
| order_status | string | Completed / Cancelled / Returned |
| sales_channel | string | E-commerce / Retail Store / Distributor |
| city | string | Order city |
| payment_method | string | Payment method |
| shipping_cost | float | Shipping cost |
| order_discount | float | Order-level discount |
| total_order_value | float | Total order value |

## order_items

| Column | Type | Description |
|---|---|---|
| order_item_id | string | Unique item identifier |
| order_id | string | FK to orders |
| product_id | string | FK to products |
| quantity | int | Units ordered |
| unit_price | float | Unit selling price |
| unit_cost | float | Unit cost |
| discount_amount | float | Discount applied |
| gross_revenue | float | quantity * unit_price |
| net_revenue | float | gross_revenue - discount_amount |
| gross_profit | float | net_revenue - quantity * unit_cost |
| returned_quantity | int | Units returned |

## marketing_campaigns

| Column | Type | Description |
|---|---|---|
| campaign_id | string | Unique campaign id |
| campaign_name | string | Campaign name |
| campaign_type | string | Type |
| marketing_channel | string | Channel |
| campaign_start | date | Start date |
| campaign_end | date | End date |
| marketing_spend | float | Spend (INR) |
| impressions | int | Impressions |
| clicks | int | Clicks |
| conversions | int | Conversions |
| campaign_region | string | Region |

## returns

| Column | Type | Description |
|---|---|---|
| return_id | string | Unique return id |
| order_id | string | FK to orders |
| order_item_id | string | FK to order_items |
| return_date | date | Return date |
| return_reason | string | Reason |
| returned_quantity | int | Units returned |
| refund_amount | float | Refund (INR) |

## inventory_snapshots

| Column | Type | Description |
|---|---|---|
| snapshot_date | date | Snapshot date |
| product_id | string | FK to products |
| warehouse | string | Warehouse |
| stock_quantity | int | Stock on hand |
| inventory_value | float | Stock value |
| units_sold_period | int | Units sold in period |
| replenishment_quantity | int | Replenished units |
| stockout_flag | int | 1 if stockout |

## operating_expenses

| Column | Type | Description |
|---|---|---|
| expense_id | string | Unique expense id |
| expense_date | date | Date |
| department | string | Department |
| expense_category | string | Category |
| region | string | Region |
| amount | float | Amount (INR) |
