# Business Requirements - ProfitPulse

## 1. Company Context

Nova Retail Group is a fictional multi-channel retail and consumer products company.
It sells through e-commerce, physical retail stores, and a distributor network across
multiple cities and product categories.

## 2. Business Problems

1. Revenue is growing but profit margins are inconsistent.
2. Certain products generate high revenue but low profit.
3. Excessive discounts are reducing profitability.
4. Marketing campaigns generate leads but not always profitable sales.
5. Customer repeat purchases are declining in some segments.
6. Some customers are becoming inactive.
7. Product returns are increasing.
8. Inventory is becoming slow-moving.
9. Some regions are underperforming.
10. Management cannot easily identify where revenue and profit are leaking.

## 3. Business Questions

- Where is the business performing well?
- Where are we losing money?
- What is causing the problem?
- What should we do next?

## 4. Objectives

- Build a unified profitability and performance intelligence platform.
- Identify profit leakage across products, customers, marketing, inventory and regions.
- Provide actionable recommendations with priority scoring.
- Make the analysis accessible via Excel, SQL, Power BI specification, and a web dashboard.

## 5. Scope

In scope:
- 24 months of synthetic transactional data
- Customer, product, order, marketing, returns, inventory, expense analytics
- Profitability, retention, marketing ROI, inventory risk, profit leakage

Out of scope:
- Real customer data
- Live ERP integration
- Real-time streaming
- Production authentication

## 6. Assumptions

- All data is synthetic and fictional.
- Currency is Indian Rupees (INR).
- Cost of goods sold is derived from unit cost * quantity.
- Operating expenses are allocated by department/region/month.
- Marketing revenue attribution uses campaign conversions mapped to orders where available.

## 7. Success Criteria

- All datasets validate cleanly.
- Dashboard loads and filters work.
- KPIs reconcile across Excel, SQL, Python and Streamlit.
- Insights are computed from data, not hardcoded.
- Documentation is complete and reproducible.
