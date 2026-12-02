-- ProfitPulse Advanced Analysis

-- Advanced 1: Revenue vs profit by month with YoY
WITH m AS (
  SELECT DATE_TRUNC('month', o.order_date) AS month,
    SUM(o.total_order_value) AS revenue,
    SUM(i.gross_profit) AS profit
  FROM fact_orders o LEFT JOIN fact_order_items i ON o.order_id=i.order_id
  WHERE o.order_status='Completed' GROUP BY 1
)
SELECT month, revenue, profit,
  revenue - LAG(revenue,12) OVER (ORDER BY month) AS yoy_rev_change,
  (revenue - LAG(revenue,12) OVER (ORDER BY month))/NULLIF(LAG(revenue,12) OVER (ORDER BY month),0) AS yoy_rev_growth
FROM m ORDER BY month;

-- Advanced 2: Top products by margin using DENSE_RANK
WITH p AS (
  SELECT product_id, SUM(net_revenue) AS revenue, SUM(gross_profit) AS profit
  FROM fact_order_items GROUP BY product_id
)
SELECT product_id, revenue, profit, profit/NULLIF(revenue,0) AS margin,
  DENSE_RANK() OVER (ORDER BY profit/NULLIF(revenue,0) DESC) AS margin_rank
FROM p ORDER BY margin DESC LIMIT 20;

-- Advanced 3: Customer lifetime value by segment
SELECT c.customer_segment,
  COUNT(DISTINCT c.customer_id) AS customers,
  SUM(o.total_order_value) AS revenue,
  SUM(o.total_order_value)/COUNT(DISTINCT c.customer_id) AS clv
FROM dim_customer c JOIN fact_orders o ON c.customer_id=o.customer_id
WHERE o.order_status='Completed' GROUP BY c.customer_segment;

-- Advanced 4: Discount impact on margin by category
SELECT p.category,
  AVG(CASE WHEN i.discount_amount=0 THEN i.gross_profit/i.net_revenue END) AS margin_no_disc,
  AVG(CASE WHEN i.discount_amount>0 THEN i.gross_profit/i.net_revenue END) AS margin_with_disc
FROM fact_order_items i JOIN dim_product p ON i.product_id=p.product_id
GROUP BY p.category;

-- Advanced 5: At-risk customers (no purchase in 90 days)
SELECT customer_id, MAX(order_date) AS last_order
FROM fact_orders WHERE order_status='Completed'
GROUP BY customer_id
HAVING MAX(order_date) < CURRENT_DATE - INTERVAL '90 days';

-- Advanced 6: Stockout impact on sales
SELECT product_id, SUM(CASE WHEN stockout_flag=1 THEN units_sold_period ELSE 0 END) AS sold_during_stockout,
  SUM(units_sold_period) AS total_sold
FROM fact_inventory GROUP BY product_id;

-- Advanced 7: Expense ratio
SELECT DATE_TRUNC('month', expense_date) AS month, SUM(amount) AS expenses
FROM fact_expenses GROUP BY 1 ORDER BY 1;

-- Advanced 8: Campaign efficiency ranking
SELECT campaign_id, marketing_channel,
  conversions::numeric/NULLIF(clicks,0) AS conv_rate,
  marketing_spend/NULLIF(conversions,0) AS cpa,
  ROW_NUMBER() OVER (PARTITION BY marketing_channel ORDER BY conversions::numeric/NULLIF(clicks,0) DESC) AS rn
FROM fact_campaigns;

-- Advanced 9: Revenue concentration (top 20% products)
WITH p AS (
  SELECT product_id, SUM(net_revenue) AS revenue FROM fact_order_items GROUP BY product_id
),
tot AS (SELECT SUM(revenue) AS total FROM p)
SELECT COUNT(*) AS products, SUM(revenue) AS top_revenue,
  SUM(revenue)/(SELECT total FROM tot) AS share
FROM (SELECT * FROM p ORDER BY revenue DESC LIMIT (SELECT CEIL(COUNT(*)*0.2) FROM p)) t;

-- Advanced 10: Customer churn proxy
SELECT customer_id, MAX(order_date) AS last_order,
  CASE WHEN MAX(order_date) < (SELECT MAX(order_date) FROM fact_orders) - INTERVAL '180 days' THEN 'Churned' ELSE 'Active' END AS status
FROM fact_orders WHERE order_status='Completed' GROUP BY customer_id;
