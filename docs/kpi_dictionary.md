# KPI Dictionary - ProfitPulse

## Sales KPIs

| KPI | Definition | Formula | Level |
|---|---|---|---|
| Total Revenue | Sum of net revenue | SUM(net_revenue) | Item-level |
| Gross Revenue | Sum of gross revenue before discounts | SUM(gross_revenue) | Item-level |
| Total Orders | Distinct orders | COUNT(DISTINCT order_id) | Order-level |
| Total Quantity Sold | Units sold | SUM(quantity) | Item-level |
| Average Order Value | Revenue per order | Total Revenue / Total Orders | Order-level |

## Profitability KPIs

| KPI | Definition | Formula | Level |
|---|---|---|---|
| COGS | Cost of goods sold | SUM(unit_cost * quantity) | Item-level |
| Gross Profit | Revenue minus COGS | Total Revenue - COGS | Item-level |
| Gross Margin % | Profit as share of revenue | Gross Profit / Total Revenue | Item-level |
| Operating Expenses | Sum of operating expenses | SUM(amount) | Expense-level |
| Operating Profit | Gross profit minus opex | Gross Profit - Operating Expenses | Mixed |
| Operating Margin % | Operating profit share | Operating Profit / Total Revenue | Mixed |
| Discount Amount | Total discounts given | SUM(discount_amount) | Item-level |
| Discount % of Revenue | Discount share | Discount Amount / Gross Revenue | Item-level |

## Growth KPIs

| KPI | Definition | Formula |
|---|---|---|
| Revenue MoM Growth % | Month-over-month revenue change | (Rev_t - Rev_t-1)/Rev_t-1 |
| Revenue YoY Growth % | Year-over-year revenue change | (Rev_t - Rev_t-12)/Rev_t-12 |
| Profit MoM Growth % | Month-over-month profit change | (Profit_t - Profit_t-1)/Profit_t-1 |

## Customer KPIs

| KPI | Definition | Formula |
|---|---|---|
| Total Customers | Distinct customers | COUNT(DISTINCT customer_id) |
| New Customers | First purchase in period | COUNT of first_purchase_date in period |
| Returning Customers | Customers with >1 order | COUNT customers with orders>1 |
| Repeat Customer Rate | Share of customers with >1 order | Returning / Total |
| Average Orders Per Customer | Orders per customer | Total Orders / Total Customers |
| Customer Lifetime Value | Avg revenue per customer | Total Revenue / Total Customers |
| RFM Segment | Recency/Frequency/Monetary bucket | See RFM logic |

## Marketing KPIs

| KPI | Definition | Formula |
|---|---|---|
| Total Marketing Spend | Sum of spend | SUM(marketing_spend) |
| Campaign Revenue | Attributed revenue | SUM attributed |
| Campaign ROI | Return on investment | (Revenue - Spend)/Spend |
| ROAS | Return on ad spend | Revenue / Spend |
| CPA | Cost per acquisition | Spend / Conversions |
| Conversion Rate | Conversions per click | Conversions / Clicks |
| CPC | Cost per click | Spend / Clicks |

## Operations KPIs

| KPI | Definition | Formula |
|---|---|---|
| Total Returns | Returned quantity | SUM(returned_quantity) |
| Return Rate | Returns share of sold units | Returns / Units Sold |
| Refund Amount | Total refunds | SUM(refund_amount) |
| Inventory Value | Stock value | SUM(inventory_value) |
| Inventory Turnover | COGS / Avg inventory | COGS / Avg Inventory Value |
| Days Inventory Outstanding | Days to sell stock | 365 / Turnover |
| Slow-Moving Inventory | Stock with low velocity | Units sold period < threshold |
| Stockout Rate | Share of snapshots with stockout | stockout_flag count / snapshots |

## Business Performance KPIs

| KPI | Definition | Formula |
|---|---|---|
| Target Achievement % | Actual vs target | Actual / Target |
| Revenue Variance | Actual - Target | Difference |
| Profit Variance | Actual profit - target | Difference |
| Estimated Profit Leakage | Sum of identified leakage | Sum of leakage items |
