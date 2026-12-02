import os
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "reports", "ProfitPulse_Case_Study.pdf")

def main():
    doc = SimpleDocTemplate(OUT, pagesize=A4)
    styles = getSampleStyleSheet()
    story = []
    sections = [
        ("Executive Summary", "ProfitPulse analyses 24 months of synthetic retail data for Nova Retail Group. Total revenue Rs 1.12B, gross profit Rs 191.6M, margin 17.1%."),
        ("Business Problem", "Revenue growing but margins inconsistent; profit leakage across products, discounts, marketing, inventory, regions."),
        ("Objectives", "Build unified profitability intelligence; identify leakage; provide prioritized recommendations."),
        ("Data Sources", "Synthetic customers, products, orders, order items, returns, campaigns, inventory, expenses."),
        ("Data Preparation", "Cleaning, type standardization, validation, derived columns."),
        ("Methodology", "KPIs, RFM, cohort, marketing ROI, inventory metrics, insights engine, action priority, forecasting."),
        ("Analysis", "Category profitability, discount impact, customer retention, marketing efficiency, inventory risk."),
        ("Key Findings", "Electronics high revenue low margin; discount rate 9.95%; at-risk customers; slow-moving stock; poor campaigns."),
        ("Financial Impact", "Estimated profit leakage from discounts, returns, poor campaigns, slow stock."),
        ("Recommendations", "Reprice Electronics; cap discounts; reallocate marketing; clearance; re-engagement."),
        ("Limitations", "Synthetic data; approximate attribution; simple forecasting; no live integration."),
        ("Conclusion", "ProfitPulse turns business data into profitable decisions."),
    ]
    for title, body in sections:
        story.append(Paragraph(title, styles["Heading2"]))
        story.append(Paragraph(body, styles["BodyText"]))
        story.append(Spacer(1, 12))
    doc.build(story)
    print("saved", OUT)

if __name__ == "__main__":
    main()
