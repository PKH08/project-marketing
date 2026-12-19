# Marketing Campaign ROI & Customer Retention Analytics

An end-to-end analytics and reporting project that evaluates marketing campaign profitability,
customer acquisition channels, and first-purchase cohort retention using Python, SQL, and a
standalone web dashboard.

[![Tests](https://img.shields.io/badge/tests-11%20passing-brightgreen)](tests)
[![Python](https://img.shields.io/badge/Python-3.12-blue)](requirements.txt)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-blue)](docker-compose.yml)
[![License](https://img.shields.io/badge/datasets-Apache%202.0%20%7C%20CC0-lightgrey)](#data-sources-and-license)

## Dashboard

Open [reports/dashboard.html](reports/dashboard.html) for the interactive portfolio report.

The dashboard includes:

- Executive KPIs: spend, attributed revenue, profit, and aggregate ROI
- Campaign ROI by marketing category
- Spend versus revenue comparisons
- Acquisition-channel churn
- Bootstrap confidence intervals
- Monthly first-purchase cohort retention heatmap

The report is a dependency-free HTML file and can be opened directly in a browser.

## Project Objectives

- Measure campaign spend, revenue, profit, ROI, conversion, and cost efficiency.
- Compare performance across influencer, social, search, and media campaigns.
- Analyze customer churn by acquisition channel.
- Measure customer retention by monthly first-purchase cohort.
- Provide reproducible Python, SQL, validation, and reporting workflows.
- Export portfolio-ready data and insights in INR.

## Key Results

| Category | Spend | Revenue | Profit | ROI |
|---|---:|---:|---:|---:|
| Influencer | ₹68.93 crore | ₹175.30 crore | ₹106.36 crore | 154.3% |
| Media | ₹41.72 crore | ₹51.07 crore | ₹9.35 crore | 22.4% |
| Search | ₹28.72 crore | ₹30.75 crore | ₹2.03 crore | 7.1% |
| Social | ₹114.53 crore | ₹98.87 crore | -₹15.66 crore | -13.7% |

- Influencer campaigns provide the strongest aggregate ROI.
- Social campaigns produce the weakest aggregate ROI and a net loss.
- Referral has the highest observed acquisition-channel churn rate at approximately 9.9%.
- Organic Search has the lowest observed acquisition-channel churn rate at approximately 8.1%.
- An influencer versus non-influencer ROI comparison is statistically significant in a Mann-Whitney
  exploratory test.

The complete findings and limitations are in [INSIGHTS.md](INSIGHTS.md).

## Architecture

```text
raw Kaggle CSV files
        |
        v
data validation
        |
        v
INR transformation
        |
        +--> processed CSV files
        |
        +--> campaign KPI and cohort analysis
                    |
                    v
             report CSV exports
                    |
                    v
             standalone HTML dashboard
```

PostgreSQL support is included for loading customers, orders, and campaign observations and for
shared SQL reporting views.

```text
src/
  data_validation.py    Source schema and integrity checks
  convert_currency.py   Fixed USD-to-INR conversion
  transform.py          Raw-to-processed transformations
  metrics.py            Campaign and cohort metrics
  analysis.py           Statistical and cohort analysis
  pipeline.py           PostgreSQL load and reconciliation
  build_dashboard.py    HTML and JSON dashboard generation

sql/
  schema.sql            PostgreSQL tables and indexes
  views.sql             Campaign, reconciliation, and cohort views
  analysis_queries.sql  Dashboard and reporting queries

tests/
  test_foundations.py
  test_pipeline.py
  test_analysis.py
  test_dashboard.py
```

## Data Sources and License

The project combines public e-commerce and campaign datasets.

| Source | Rows | Use |
|---|---:|---|
| E-Commerce Customer Behavior & Sales 2020-2026 | 8,000 customers | Customer attributes and observed churn |
| Orders | 25,000 transactions | Purchases, revenue, and cohort activity |
| Monthly revenue | 75 observations | Revenue reporting context |
| Product summary | 140 products | Product-level reference data |
| Marketing spending campaign data | 308 observations | Spend, impressions, clicks, leads, orders, and revenue |
| Customer segmentation 2026 | 50,000 customers | Segmentation and customer-value reference data |

Source references:

- [EDA Customers, Churn & Revenue Kaggle kernel](https://www.kaggle.com/code/tolstoyjustin/eda-customers-churn-revenue)
- [E-Commerce Customer Behavior and Sales 2020-2026 dataset](https://www.kaggle.com/datasets/meruvakodandasuraj/e-commerce-customer-behavior-and-sales-20202026)
- [E-Commerce Customer Segmentation 2026 dataset](https://www.kaggle.com/datasets/datascikhan/e-commerce-customer-segmentation-2026)
- [Marketing Spending dataset](https://www.kaggle.com/datasets/sinderpreet/analyze-the-marketing-spending)

The principal datasets use Apache-2.0 and CC0 licensing. Review Kaggle terms and source licenses
before redistribution or commercial use.

## Currency

All monetary values use Indian Rupees. The project applies a fixed conversion of:

```text
1 USD = 83 INR
```

Monetary source and report fields use `_inr` suffixes. Currency conversion does not change ROI,
rates, or statistical conclusions.

## Getting Started

### 1. Create a Python environment

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

### 2. Run validation and transformations

```bash
python src/data_validation.py
python src/transform.py
python src/metrics.py
```

This creates processed files in `data/processed/` and reconciliation reports in `reports/`.

### 3. Generate analysis and dashboard outputs

```bash
python src/analysis.py
python src/build_dashboard.py
```

Open [reports/dashboard.html](reports/dashboard.html) to view the report.

The reproducible Jupyter workflow is available at
[notebooks/campaign_retention_analysis.ipynb](notebooks/campaign_retention_analysis.ipynb).

### 4. Run tests

```bash
python -m pytest tests -q
```

The test suite covers source validation, KPI calculations, cohort behavior, statistical exports,
PostgreSQL pipeline requirements, and dashboard structure.

## PostgreSQL Pipeline

Start PostgreSQL with Docker:

```bash
docker compose up -d postgres
```

Run the complete load and reconciliation workflow:

```bash
python src/pipeline.py --dsn "postgresql://marketing:marketing@localhost:5432/marketing"
```

Alternatively, set the `DATABASE_URL` environment variable:

```text
DATABASE_URL=postgresql://marketing:marketing@localhost:5432/marketing
```

Then run:

```bash
python src/pipeline.py
```

The pipeline validates source data, applies the schema and views, truncates and reloads the core
tables, and checks Python and PostgreSQL order totals for reconciliation.

Apply the SQL manually if Docker is unavailable:

```sql
\i sql/schema.sql
\i sql/views.sql
\i sql/analysis_queries.sql
```

## Methodology

### Campaign ROI

```text
Profit = Revenue - Spend
ROI = (Revenue - Spend) / Spend
Cost per Lead = Spend / Leads
Cost per Order = Spend / Orders
Lead-to-Order Rate = Orders / Leads
```

### Cohort Retention

Each customer's cohort month is the month of their first observed order. Retention in month `n`
is the distinct number of customers placing at least one order in that month divided by the
original cohort size.

### Statistical Analysis

- Campaign-category bootstrap confidence intervals
- Mann-Whitney comparisons between category-level campaign ROI
- Cohen's d effect-size estimates
- Customer acquisition-channel churn summaries

See [METHODOLOGY.md](METHODOLOGY.md) for definitions and assumptions.

## Quality and Reconciliation

Validation includes:

- Required source columns
- Duplicate customer and order identifiers
- Orphan order customer identifiers
- Negative campaign metrics
- Python/PostgreSQL order counts and revenue totals

Current source counts:

- 8,000 customers
- 25,000 orders
- 7,663 customers represented in the order table
- 308 campaign observations
- 11 automated tests

## Limitations

- Campaign revenue is reported by source category and is not linked to individual customer exposures.
- The campaign source is observational, so the analysis does not establish causality.
- Customer cohort retention only reflects orders observed in the supplied data.
- Later cohorts may have incomplete follow-up windows.
- The INR conversion is fixed for analysis and is not a live exchange-rate feed.

## Continuous Integration

The GitHub Actions workflow in [.github/workflows/ci.yml](.github/workflows/ci.yml):

1. Installs dependencies.
2. Runs data validation and transformation.
3. Generates metrics and analysis outputs.
4. Builds the dashboard.
5. Executes the complete test suite.
