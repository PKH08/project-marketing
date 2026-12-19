CREATE OR REPLACE VIEW campaign_kpis AS
SELECT
    campaign_id,
    campaign_name,
    category,
    campaign_date,
    impressions,
    spend_inr,
    clicks,
    leads,
    orders,
    revenue_inr,
    CASE WHEN spend_inr > 0
        THEN (revenue_inr - spend_inr) / spend_inr
        ELSE NULL END AS roi,
    revenue_inr - spend_inr AS profit_inr,
    CASE WHEN impressions > 0
        THEN 1.0 * clicks / impressions
        ELSE NULL END AS click_through_rate,
    CASE WHEN clicks > 0
        THEN 1.0 * leads / clicks
        ELSE NULL END AS lead_conversion_rate,
    CASE WHEN leads > 0
        THEN 1.0 * orders / leads
        ELSE NULL END AS lead_to_order_rate,
    CASE WHEN orders > 0
        THEN spend_inr / orders
        ELSE NULL END AS cost_per_order,
    CASE WHEN leads > 0
        THEN spend_inr / leads
        ELSE NULL END AS cost_per_lead
FROM campaigns;

CREATE OR REPLACE VIEW order_reconciliation AS
SELECT
    COUNT(*) AS order_count,
    SUM(total_amount_inr) AS order_revenue_inr,
    COUNT(DISTINCT customer_id) AS active_customers
FROM orders;

CREATE OR REPLACE VIEW cohort_base AS
WITH first_purchase AS (
    SELECT
        customer_id,
        DATE_TRUNC('month', MIN(order_date))::DATE AS cohort_month
    FROM orders
    GROUP BY customer_id
)
SELECT
    f.cohort_month,
    o.customer_id,
    DATE_TRUNC('month', o.order_date)::DATE AS activity_month,
    (EXTRACT(YEAR FROM AGE(DATE_TRUNC('month', o.order_date), f.cohort_month)) * 12
     + EXTRACT(MONTH FROM AGE(DATE_TRUNC('month', o.order_date), f.cohort_month)))::INTEGER AS cohort_index
FROM first_purchase f
JOIN orders o ON o.customer_id = f.customer_id;
