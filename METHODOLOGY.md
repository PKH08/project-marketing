# Methodology

## Attribution

The campaign source is observed at campaign level. It provides spend, impressions, clicks, leads,
orders, and revenue but does not provide customer-level campaign exposures. The project therefore
reports campaign revenue as supplied by the source rather than inferring customer-level attribution.
No causal effect is claimed.

## Campaign metrics

- **Profit:** `revenue_inr - spend_inr`
- INR source columns use `_inr` suffixes; conversion rate: 1 USD = 83 INR.
- **ROI:** `(revenue_inr - spend_inr) / spend_inr`
- **Click-through rate:** `clicks / impressions`
- **Lead conversion rate:** `leads / clicks`
- **Lead-to-order rate:** `orders / leads`
- **Cost per lead:** `spend_inr / leads`
- **Cost per order:** `spend_inr / orders`

Metrics with zero denominators are not assigned a finite value.

## Retention

A customer's cohort month is the month of that customer's first observed order. Month zero contains
all customers in the cohort. Subsequent retention is the number of distinct customers with at least
one order in the month relative to the original cohort size.

Cohorts after the latest complete observed month should be interpreted cautiously because their
eligible follow-up history is incomplete.

## Statistical analysis

The category bootstrap resamples campaign observations within category and reports 5th and 95th
percentiles for aggregate profit and ROI. Mann-Whitney tests compare campaign-level ROI for each
category against all other categories. Cohen's d is included as an effect-size indicator.

These tests are exploratory and do not establish causality.

## Data quality

Validation checks:

- Required source columns
- Duplicate customer and order identifiers
- Orphan order customer identifiers
- Negative campaign metrics
- Python/PostgreSQL order counts and revenue reconciliation

Source observations:

- 8,000 customers
- 25,000 orders
- 7,663 customers represented in the order table
- 308 campaign observations
