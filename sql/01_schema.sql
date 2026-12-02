-- ProfitPulse SQL Schema (PostgreSQL)
-- Star schema for analytical queries.

CREATE TABLE dim_customer (
    customer_id VARCHAR(20) PRIMARY KEY,
    customer_name VARCHAR(100),
    signup_date DATE,
    age_group VARCHAR(20),
    city VARCHAR(50),
    state VARCHAR(50),
    customer_segment VARCHAR(30),
    acquisition_channel VARCHAR(30),
    first_purchase_date DATE,
    preferred_channel VARCHAR(30)
);

CREATE TABLE dim_product (
    product_id VARCHAR(20) PRIMARY KEY,
    product_name VARCHAR(150),
    category VARCHAR(50),
    subcategory VARCHAR(50),
    brand VARCHAR(50),
    unit_cost NUMERIC(12,2),
    selling_price NUMERIC(12,2),
    supplier VARCHAR(50),
    product_status VARCHAR(20)
);

CREATE TABLE dim_region (
    region_id SERIAL PRIMARY KEY,
    city VARCHAR(50),
    state VARCHAR(50)
);

CREATE TABLE dim_channel (
    channel_id SERIAL PRIMARY KEY,
    channel_name VARCHAR(40)
);

CREATE TABLE dim_date (
    date_key DATE PRIMARY KEY,
    year INT,
    quarter VARCHAR(5),
    month INT,
    month_name VARCHAR(15),
    week INT,
    day INT
);

CREATE TABLE fact_orders (
    order_id VARCHAR(20) PRIMARY KEY,
    customer_id VARCHAR(20) REFERENCES dim_customer(customer_id),
    order_date DATE REFERENCES dim_date(date_key),
    order_status VARCHAR(20),
    sales_channel VARCHAR(30),
    city VARCHAR(50),
    payment_method VARCHAR(30),
    shipping_cost NUMERIC(12,2),
    order_discount NUMERIC(12,2),
    total_order_value NUMERIC(12,2)
);

CREATE TABLE fact_order_items (
    order_item_id VARCHAR(20) PRIMARY KEY,
    order_id VARCHAR(20) REFERENCES fact_orders(order_id),
    product_id VARCHAR(20) REFERENCES dim_product(product_id),
    quantity INT,
    unit_price NUMERIC(12,2),
    unit_cost NUMERIC(12,2),
    discount_amount NUMERIC(12,2),
    gross_revenue NUMERIC(12,2),
    net_revenue NUMERIC(12,2),
    gross_profit NUMERIC(12,2),
    returned_quantity INT
);

CREATE TABLE fact_returns (
    return_id VARCHAR(20) PRIMARY KEY,
    order_id VARCHAR(20) REFERENCES fact_orders(order_id),
    order_item_id VARCHAR(20) REFERENCES fact_order_items(order_item_id),
    return_date DATE,
    return_reason VARCHAR(40),
    returned_quantity INT,
    refund_amount NUMERIC(12,2)
);

CREATE TABLE fact_campaigns (
    campaign_id VARCHAR(20) PRIMARY KEY,
    campaign_name VARCHAR(100),
    campaign_type VARCHAR(40),
    marketing_channel VARCHAR(40),
    campaign_start DATE,
    campaign_end DATE,
    marketing_spend NUMERIC(12,2),
    impressions BIGINT,
    clicks BIGINT,
    conversions BIGINT,
    campaign_region VARCHAR(50)
);

CREATE TABLE fact_inventory (
    snapshot_id SERIAL PRIMARY KEY,
    snapshot_date DATE,
    product_id VARCHAR(20) REFERENCES dim_product(product_id),
    warehouse VARCHAR(30),
    stock_quantity INT,
    inventory_value NUMERIC(12,2),
    units_sold_period INT,
    replenishment_quantity INT,
    stockout_flag INT
);

CREATE TABLE fact_expenses (
    expense_id VARCHAR(20) PRIMARY KEY,
    expense_date DATE,
    department VARCHAR(40),
    expense_category VARCHAR(40),
    region VARCHAR(50),
    amount NUMERIC(12,2)
);

-- Indexes
CREATE INDEX idx_orders_date ON fact_orders(order_date);
CREATE INDEX idx_orders_customer ON fact_orders(customer_id);
CREATE INDEX idx_items_order ON fact_order_items(order_id);
CREATE INDEX idx_items_product ON fact_order_items(product_id);
CREATE INDEX idx_returns_order ON fact_returns(order_id);
CREATE INDEX idx_inventory_product ON fact_inventory(product_id);
CREATE INDEX idx_expenses_date ON fact_expenses(expense_date);
