# Power BI - ProfitPulse

This folder contains the Power BI specification and supporting files.

## Files
- data_model.md - star schema and relationships
- measures.dax - DAX measure library
- report_layout.md - page layouts
- theme.json - Power BI theme
- screenshots/ - report screenshots (add after build)
- sample_data/ - Power BI-ready CSV copies

## Implementation Guide
See docs and reports for full steps. Summary:
1. Open Power BI Desktop.
2. Get Data -> Text/CSV -> load processed CSVs.
3. Build star schema relationships.
4. Create date table and mark as date table.
5. Import measures from measures.dax.
6. Apply theme.json.
7. Build pages per report_layout.md.
8. Validate KPIs.
9. Publish to Power BI Service (synthetic data only).

## Limitations
- No .pbix included; build in Power BI Desktop.
- Power BI Service public sharing requires appropriate licensing.
