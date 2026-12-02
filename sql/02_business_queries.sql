-- ProfitPulse Business Queries
-- Each query includes a plain-English explanation.

-- 1. Monthly revenue
-- Explanation: Total net revenue per month.
SELECT DATE_TRUNC('month', order_date) AS month, SUM(total_order_value) AS revenue
FROM fact_orders
WHERE order_status = 'Completed'
GROUP BY 1 ORDER BY 1;

-- 2. Monthly profit
-- Explanation: Gross profit per month from order items.
SELECT DATE_TRUNC('month', o.order_date) AS month, SUM(i.gross_profit) AS profit
FROM fact_order_items i JOIN fact_orders o ON i.order_id = o.order_id
WHERE o.order_status = 'Completed'
GROUP BY 1 ORDER BY 1;

-- 3. Revenue growth (MoM)
-- Explanation: Month-over-month revenue change using LAG.
WITH m AS (
  SELECT DATE_TRUNC('month', order_date) AS month, SUM(total_order_value) AS revenue
  FROM fact_orders WHERE order_status='Completed' GROUP BY 1
)
SELECT month, revenue,
  revenue - LAG(revenue) OVER (ORDER BY month) AS change,
  (revenue - LAG(revenue) OVER (ORDER BY month)) / NULLIF(LAG(revenue) OVER (ORDER BY month),0) AS growth_pct
FROM m ORDER BY month;

-- 4. Profit growth (MoM)
-- Explanation: Month-over-month profit change.
WITH m AS (
  SELECT DATE_TRUNC('month', o.order_date) AS month, SUM(i.gross_profit) AS profit
  FROM fact_order_items i JOIN fact_orders o ON i.order_id=o.order_id
  WHERE o.order_status='Completed' GROUP BY 1
)
SELECT month, profit, profit - LAG(profit) OVER (ORDER BY month) AS change
FROM m ORDER BY month;

-- 5. Gross margin overall
-- Explanation: Gross profit divided by revenue.
SELECT SUM(gross_profit)/NULLIF(SUM(net_revenue),0) AS gross_margin_pct
FROM fact_order_items;

-- 6. Best products by revenue
-- Explanation: Top 10 products by net revenue.
SELECT p.product_name, SUM(i.net_revenue) AS revenue
FROM fact_order_items i JOIN dim_product p ON i.product_id=p.product_id
GROUP BY p.product_name ORDER BY revenue DESC LIMIT 10;

-- 7. Worst products by revenue
-- Explanation: Bottom 10 products by net revenue.
SELECT p.product_name, SUM(i.net_revenue) AS revenue
FROM fact_order_items i JOIN dim_product p ON i.product_id=p.product_id
GROUP BY p.product_name ORDER BY revenue ASC LIMIT 10;

-- 8. Product profitability
-- Explanation: Revenue, profit and margin per product.
SELECT p.product_name, p.category,
  SUM(i.net_revenue) AS revenue, SUM(i.gross_profit) AS profit,
  SUM(i.gross_profit)/NULLIF(SUM(i.net_revenue),0) AS margin
FROM fact_order_items i JOIN dim_product p ON i.product_id=p.product_id
GROUP BY p.product_name, p.category ORDER BY profit DESC;

-- 9. Category profitability
-- Explanation: Profit by category.
SELECT p.category, SUM(i.net_revenue) AS revenue, SUM(i.gross_profit) AS profit,
  SUM(i.gross_profit)/NULLIF(SUM(i.net_revenue),0) AS margin
FROM fact_order_items i JOIN dim_product p ON i.product_id=p.product_id
GROUP BY p.category ORDER BY profit DESC;

-- 10. City performance
-- Explanation: Revenue and profit by city.
SELECT o.city, SUM(o.total_order_value) AS revenue
FROM fact_orders o WHERE o.order_status='Completed'
GROUP BY o.city ORDER BY revenue DESC;

-- 11. Channel performance
-- Explanation: Revenue, orders and AOV by sales channel.
SELECT sales_channel, COUNT(*) AS orders, SUM(total_order_value) AS revenue,
  AVG(total_order_value) AS aov
FROM fact_orders WHERE order_status='Completed'
GROUP BY sales_channel ORDER BY revenue DESC;

-- 12. Average order value
-- Explanation: Overall AOV.
SELECT AVG(total_order_value) AS aov FROM fact_orders WHERE order_status='Completed';

-- 13. Discount analysis
-- Explanation: Total discount by category.
SELECT p.category, SUM(i.discount_amount) AS discount
FROM fact_order_items i JOIN dim_product p ON i.product_id=p.product_id
GROUP BY p.category ORDER BY discount DESC;

-- 14. Discount impact on profit
-- Explanation: Correlation-ish: margin by discount bucket.
SELECT CASE WHEN discount_amount=0 THEN 'No Discount'
            WHEN discount_amount < 50 THEN 'Low'
            WHEN discount_amount < 200 THEN 'Medium'
            ELSE 'High' END AS discount_bucket,
  COUNT(*) AS lines, AVG(gross_profit) AS avg_profit, AVG(net_revenue) AS avg_rev
FROM fact_order_items GROUP BY 1 ORDER BY 1;

-- 15. Return rate
-- Explanation: Returned units / sold units.
SELECT SUM(returned_quantity)::numeric / NULLIF(SUM(quantity),0) AS return_rate
FROM fact_order_items;

-- 16. Return reasons
-- Explanation: Returns grouped by reason.
SELECT return_reason, COUNT(*) AS returns, SUM(refund_amount) AS refund
FROM fact_returns GROUP BY return_reason ORDER BY returns DESC;

-- 17. Customer repeat purchases
-- Explanation: Customers with more than one order.
SELECT COUNT(*) AS repeat_customers FROM (
  SELECT customer_id FROM fact_orders WHERE order_status='Completed'
  GROUP BY customer_id HAVING COUNT(*) > 1
) t;

-- 18. Customer retention (monthly)
-- Explanation: Distinct customers per month.
SELECT DATE_TRUNC('month', order_date) AS month, COUNT(DISTINCT customer_id) AS customers
FROM fact_orders WHERE order_status='Completed'
GROUP BY 1 ORDER BY 1;

-- 19. Customer segmentation
-- Explanation: Customers by segment.
SELECT c.customer_segment, COUNT(DISTINCT c.customer_id) AS customers
FROM dim_customer c GROUP BY c.customer_segment ORDER BY customers DESC;

-- 20. RFM analysis
-- Explanation: Recency, frequency, monetary per customer.
WITH rfm AS (
  SELECT customer_id,
    MAX(order_date) AS last_order,
    COUNT(*) AS freq,
    SUM(total_order_value) AS monetary
  FROM fact_orders WHERE order_status='Completed' GROUP BY customer_id
)
SELECT customer_id, last_order, freq, monetary,
  NTILE(5) OVER (ORDER BY last_order) AS r_score,
  NTILE(5) OVER (ORDER BY freq) AS f_score,
  NTILE(5) OVER (ORDER BY monetary) AS m_score
FROM rfm;

-- 21. Customer cohort analysis
-- Explanation: Cohort by first purchase month.
WITH firstp AS (
  SELECT customer_id, DATE_TRUNC('month', MIN(order_date)) AS cohort
  FROM fact_orders WHERE order_status='Completed' GROUP BY customer_id
),
act AS (
  SELECT o.customer_id, DATE_TRUNC('month', o.order_date) AS act_month
  FROM fact_orders o WHERE o.order_status='Completed'
)
SELECT f.cohort, a.act_month,
  COUNT(DISTINCT a.customer_id) AS customers
FROM firstp f JOIN act a ON f.customer_id=a.customer_id
GROUP BY f.cohort, a.act_month ORDER BY f.cohort, a.act_month;

-- 22. Marketing ROI
-- Explanation: ROI per campaign using spend and attributed conversions.
SELECT campaign_id, campaign_name, marketing_channel, marketing_spend, conversions,
  (conversions * 1000.0 - marketing_spend) / NULLIF(marketing_spend,0) AS roi_proxy
FROM fact_campaigns ORDER BY roi_proxy DESC;

-- 23. Campaign conversion
-- Explanation: Conversion rate per campaign.
SELECT campaign_id, conversions, clicks,
  conversions::numeric/NULLIF(clicks,0) AS conversion_rate
FROM fact_campaigns ORDER BY conversion_rate DESC;

-- 24. Customer acquisition cost
-- Explanation: Spend per conversion.
SELECT campaign_id, marketing_spend, conversions,
  marketing_spend/NULLIF(conversions,0) AS cpa
FROM fact_campaigns ORDER BY cpa;

-- 25. Inventory turnover
-- Explanation: COGS / avg inventory value.
SELECT SUM(i.quantity*i.unit_cost) / NULLIF(AVG(inv.inventory_value),0) AS turnover
FROM fact_order_items i, fact_inventory inv;

-- 26. Slow-moving inventory
-- Explanation: Products with low units sold in period.
SELECT product_id, SUM(units_sold_period) AS sold, AVG(stock_quantity) AS avg_stock
FROM fact_inventory GROUP BY product_id
HAVING SUM(units_sold_period) < 50 ORDER BY sold ASC;

-- 27. Stockout analysis
-- Explanation: Stockout rate by product.
SELECT product_id,
  SUM(stockout_flag)::numeric / COUNT(*) AS stockout_rate
FROM fact_inventory GROUP BY product_id ORDER BY stockout_rate DESC;

-- 28. Expense analysis
-- Explanation: Expenses by department.
SELECT department, SUM(amount) AS total FROM fact_expenses GROUP BY department ORDER BY total DESC;

-- 29. Regional profit analysis
-- Explanation: Profit by region via order city mapping (simplified).
SELECT o.city, SUM(i.gross_profit) AS profit
FROM fact_order_items i JOIN fact_orders o ON i.order_id=o.order_id
GROUP BY o.city ORDER BY profit DESC;

-- 30. Revenue and profit ranking
-- Explanation: Rank products by revenue and profit.
SELECT p.product_name,
  SUM(i.net_revenue) AS revenue,
  SUM(i.gross_profit) AS profit,
  RANK() OVER (ORDER BY SUM(i.net_revenue) DESC) AS revenue_rank,
  RANK() OVER (ORDER BY SUM(i.gross_profit) DESC) AS profit_rank
FROM fact_order_items i JOIN dim_product p ON i.product_id=p.product_id
GROUP BY p.product_name;
