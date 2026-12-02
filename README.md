# ProfitPulse

## Business Performance & Profitability Intelligence

Turn Business Data Into Profitable Decisions.

## Overview

ProfitPulse is an end-to-end business intelligence platform built for Nova Retail Group,
a fictional multi-channel retail company. It helps management identify where the business
performs well, where money is lost, what causes the problem, and what to do next.

All data is synthetic and used for demonstration and portfolio purposes.

## Business Problem

- Revenue growing but margins inconsistent.
- High-revenue, low-profit products.
- Excessive discounts hurting profitability.
- Marketing campaigns with poor returns.
- Declining repeat purchases and inactive customers.
- Rising returns and slow-moving inventory.
- Underperforming regions.

## Objectives

- Build a unified profitability and performance intelligence platform.
- Identify profit leakage across products, customers, marketing, inventory, regions.
- Provide actionable recommendations with priority scoring.
- Make analysis accessible via Excel, SQL, Power BI specification, and a web dashboard.

## Technology Stack

Python, Pandas, NumPy, Faker, SQL (PostgreSQL), Excel (openpyxl), Power BI (DAX), Streamlit, Plotly, pytest.

## Dataset

24 months (2024-2025) of synthetic data:
- 15,000 customers
- 250 products
- 50,000 orders
- ~119,000 order items
- 5,000 returns
- 150 campaigns
- ~28,700 inventory snapshots
- 5,000 expenses

## Project Architecture

See docs/technical_architecture.md.

## Data Model

Star schema with fact and dimension tables. See docs/data_model.md.

## Dashboard Pages

1. Executive Overview
2. Product Profitability
3. Customer Intelligence
4. Marketing ROI
5. Inventory & Operations
6. Profit Leakage
7. Data Explorer

## KPIs

Revenue, Gross Profit, Gross Margin %, Total Orders, AOV, COGS, Operating Profit, Return Rate,
Inventory Turnover, Marketing ROI, CPA, Conversion Rate, CLV, RFM segments. See docs/kpi_dictionary.md.

## Business Insights

Automated insights engine with financial impact and recommended actions. See reports/business_insights.md.

## Methodology

See reports/methodology.md.

## Excel Analysis

ProfitPulse_MIS.xlsx with formulas, summary sheets, charts. See excel/Excel_Methodology.md.

## SQL Analysis

30+ business queries plus advanced analysis and views. See sql/.

## Power BI

Star schema, DAX measures, report layout, theme. See powerbi/.

## Installation

```bash
pip install -r requirements.txt
python python/generate_data.py
python python/clean_data.py
python python/validate_data.py
```

## Run Locally

```bash
streamlit run app/Home.py
```

## Data Limitations

Synthetic data; not real business data. Findings are for demonstration.

## Synthetic Data Disclosure

All data is fictional and generated for demonstration and portfolio purposes.

## Future Improvements

- Real data integration
- Advanced forecasting models
- Authentication
- Automated refresh
