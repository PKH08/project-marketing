CREATE TABLE IF NOT EXISTS customers (
    customer_id VARCHAR(20) PRIMARY KEY,
    country VARCHAR(100),
    age INTEGER,
    gender VARCHAR(30),
    membership_tier VARCHAR(30),
    registration_date DATE,
    total_orders INTEGER,
    total_spend_inr NUMERIC(14, 2),
    avg_order_value_inr NUMERIC(14, 2),
    days_since_last_purchase INTEGER,
    preferred_category VARCHAR(100),
    preferred_device VARCHAR(30),
    preferred_payment_method VARCHAR(50),
    acquisition_channel VARCHAR(50),
    reviews_given INTEGER,
    avg_review_score NUMERIC(4, 2),
    returns_made INTEGER,
    wishlist_items INTEGER,
    newsletter_subscribed BOOLEAN,
    churned BOOLEAN
);

CREATE TABLE IF NOT EXISTS orders (
    order_id VARCHAR(20) PRIMARY KEY,
    customer_id VARCHAR(20) NOT NULL REFERENCES customers(customer_id),
    order_date DATE NOT NULL,
    year INTEGER,
    month INTEGER,
    quarter VARCHAR(10),
    day_of_week VARCHAR(20),
    product_name VARCHAR(200),
    category VARCHAR(100),
    unit_price_inr NUMERIC(14, 2),
    quantity INTEGER,
    subtotal_inr NUMERIC(14, 2),
    discount_pct NUMERIC(8, 2),
    discount_amount_inr NUMERIC(14, 2),
    shipping_fee_inr NUMERIC(14, 2),
    tax_pct NUMERIC(8, 2),
    tax_amount_inr NUMERIC(14, 2),
    total_amount_inr NUMERIC(14, 2),
    payment_method VARCHAR(50),
    device_used VARCHAR(30),
    delivery_days INTEGER,
    delivery_date DATE,
    order_status VARCHAR(30),
    returned BOOLEAN,
    customer_rating NUMERIC(3, 1),
    session_duration_minutes NUMERIC(8, 2),
    pages_viewed_before_purchase INTEGER,
    is_repeat_customer BOOLEAN
);

CREATE TABLE IF NOT EXISTS campaigns (
    source_row_id INTEGER PRIMARY KEY,
    campaign_date DATE NOT NULL,
    campaign_name VARCHAR(200),
    category VARCHAR(50),
    campaign_id VARCHAR(50),
    impressions BIGINT,
    spend_inr NUMERIC(14, 2),
    clicks BIGINT,
    leads BIGINT,
    orders BIGINT,
    revenue_inr NUMERIC(14, 2)
);

CREATE INDEX IF NOT EXISTS idx_orders_customer_date
    ON orders(customer_id, order_date);
CREATE INDEX IF NOT EXISTS idx_orders_date
    ON orders(order_date);
CREATE INDEX IF NOT EXISTS idx_campaigns_date_category
    ON campaigns(campaign_date, category);
