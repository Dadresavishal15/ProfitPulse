# Data Model - ProfitPulse

## Star Schema (Power BI / SQL)

### Fact Tables
- fact_orders (order-level)
- fact_order_items (item-level, primary sales fact)
- fact_returns
- fact_inventory
- fact_expenses
- fact_campaigns

### Dimension Tables
- dim_customer
- dim_product
- dim_date
- dim_region
- dim_channel

## Relationships

- fact_order_items.order_id -> fact_orders.order_id
- fact_orders.customer_id -> dim_customer.customer_id
- fact_order_items.product_id -> dim_product.product_id
- fact_orders.city/region -> dim_region
- fact_orders.sales_channel -> dim_channel
- fact_returns.order_id -> fact_orders.order_id
- fact_returns.order_item_id -> fact_order_items.order_item_id
- fact_inventory.product_id -> dim_product.product_id
- fact_campaigns.campaign_region -> dim_region.region
- All date columns -> dim_date.date

## Grain
- fact_order_items: one row per product line in an order
- fact_orders: one row per order
- fact_returns: one row per return
- fact_inventory: product x warehouse x snapshot_date
- fact_expenses: one row per expense
- fact_campaigns: one row per campaign

## Notes
- Date table is a proper calendar table with Year, Quarter, Month, Week.
- Use single-direction relationships from dimensions to facts.
- Avoid many-to-many where possible; use bridge only if needed.
