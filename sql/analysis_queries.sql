-- Monthly campaign ranking
SELECT *
FROM campaign_kpis
ORDER BY roi DESC NULLS LAST;

-- Category summary
SELECT
    category,
    SUM(spend_inr) AS spend_inr,
    SUM(revenue_inr) AS revenue_inr,
    SUM(revenue_inr - spend_inr) AS profit_inr,
    CASE WHEN SUM(spend_inr) > 0
        THEN SUM(revenue_inr - spend_inr) / SUM(spend_inr)
        ELSE NULL END AS roi,
    SUM(orders) AS orders,
    CASE WHEN SUM(orders) > 0
        THEN SUM(spend_inr) / SUM(orders)
        ELSE NULL END AS cost_per_order
FROM campaigns
GROUP BY category
ORDER BY roi DESC NULLS LAST;

-- Cohort retention counts and percentages
WITH cohort_sizes AS (
    SELECT cohort_month, COUNT(DISTINCT customer_id) AS cohort_size
    FROM cohort_base
    GROUP BY cohort_month
),
active AS (
    SELECT
        cohort_month,
        cohort_index,
        COUNT(DISTINCT customer_id) AS active_customers
    FROM cohort_base
    GROUP BY cohort_month, cohort_index
)
SELECT
    a.cohort_month,
    a.cohort_index,
    s.cohort_size,
    a.active_customers,
    1.0 * a.active_customers / s.cohort_size AS retention_rate
FROM active a
JOIN cohort_sizes s ON s.cohort_month = a.cohort_month
ORDER BY a.cohort_month, a.cohort_index;
