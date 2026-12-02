# Technical Architecture - ProfitPulse

## Layers

1. Data Generation (Python, Faker, numpy) -> data/raw CSVs
2. Data Cleaning (Python, pandas) -> data/processed CSVs
3. Validation (Python) -> validation report
4. Analytics (Python modules) -> insights, actions, forecasts
5. SQL (PostgreSQL scripts) -> schema, queries, views
6. Excel MIS (openpyxl) -> workbook
7. Power BI (spec + DAX + theme) -> implementation guide
8. Streamlit App (Plotly) -> online dashboard
9. Portfolio Website (HTML/CSS/JS)
10. Documentation & Reports

## Data Flow

generate_data.py -> data/raw/*.csv
clean_data.py -> data/processed/*.csv
validate_data.py -> validation report
Streamlit reads data/processed (falls back to raw)
Excel builder reads processed
SQL scripts load processed CSVs

## Deployment

- Streamlit Community Cloud (free) using requirements.txt
- GitHub repository for code
- Power BI Service (manual, synthetic data only)

## Security

- No secrets in repo
- Only synthetic data published
- .streamlit/secrets.toml ignored
