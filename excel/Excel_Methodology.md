# Excel MIS Methodology - ProfitPulse

## Sheets
- Cover, Executive Summary, Raw data sheets, KPI Calculations, Product/Customer/Marketing/Inventory Analysis, Monthly MIS, Business Action Tracker.

## Formulas Used
- SUM, SUMIFS, COUNTA, AVERAGEIFS, IF, IFERROR, XLOOKUP (where applicable).

## How to Refresh
1. Regenerate data (python/generate_data.py, clean_data.py).
2. Re-run python/build_excel.py to rebuild workbook.
3. Or manually update raw sheets and recalc.

## PivotTables
Actual PivotTables are not embedded by openpyxl reliably. Use pivot-ready raw sheets:
- Select raw range -> Insert -> PivotTable.
- Create slicers for Region, Category, Channel.

## Data Validation
Use Data > Data Validation for dropdowns (e.g., Status in Action Tracker).

## Notes
- Currency INR.
- Synthetic data only.
