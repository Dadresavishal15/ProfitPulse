# Methodology - ProfitPulse

## Data Generation
Synthetic data generated with Python (Faker, numpy) using a fixed seed (42) for reproducibility.
Referential integrity enforced between all tables.

## Data Cleaning
Type standardization, date parsing, derived columns (year, month, margin).

## Validation
Automated checks for duplicates, missing values, invalid dates, negative values, calculated totals, FK integrity, statuses.

## Analysis
KPIs computed at item/order/customer/channel/region levels. RFM segmentation, cohort activity, marketing ROI, inventory metrics.

## Forecasting
Trend extrapolation with conservative/expected/optimistic scenarios. Limitations documented.

## Tools
Python, SQL, Excel, Power BI specification, Streamlit.
