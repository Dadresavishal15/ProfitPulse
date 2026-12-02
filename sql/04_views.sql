-- ProfitPulse Views

CREATE OR REPLACE VIEW v_monthly_revenue AS
SELECT DATE_TRUNC('month', order_date) AS month, SUM(total_order_value) AS revenue
FROM fact_orders WHERE order_status='Completed' GROUP BY 1;

CREATE OR REPLACE VIEW v_product_profitability AS
SELECT p.product_id, p.product_name, p.category,
  SUM(i.net_revenue) AS revenue, SUM(i.gross_profit) AS profit,
  SUM(i.gross_profit)/NULLIF(SUM(i.net_revenue),0) AS margin
FROM fact_order_items i JOIN dim_product p ON i.product_id=p.product_id
GROUP BY p.product_id, p.product_name, p.category;

CREATE OR REPLACE VIEW v_customer_rfm AS
WITH rfm AS (
  SELECT customer_id, MAX(order_date) AS last_order, COUNT(*) AS freq, SUM(total_order_value) AS monetary
  FROM fact_orders WHERE order_status='Completed' GROUP BY customer_id
)
SELECT customer_id, last_order, freq, monetary FROM rfm;

CREATE OR REPLACE VIEW v_campaign_performance AS
SELECT campaign_id, campaign_name, marketing_channel, marketing_spend, conversions, clicks,
  conversions::numeric/NULLIF(clicks,0) AS conversion_rate,
  marketing_spend/NULLIF(conversions,0) AS cpa
FROM fact_campaigns;
