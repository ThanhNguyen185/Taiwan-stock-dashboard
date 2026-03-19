import pandas as pd

COLUMN_MAP = {
    "Ticker": "ticker",
    "Year": "year",
    "ROE": "roe",
    "ROA": "roa",
    "ROIC": "roic",
    "Gross profit margin": "gross_margin",
    "Operating profit margin": "operating_margin",
    "OCF/NI": "ocf_ni",
    "FCF": "fcf",
    "Total Asset Turnover": "asset_turnover",
    "Inventory Turnover": "inventory_turnover",
    "Accounts Receivable Turnover": "ar_turnover",
    "P/E": "pe",
    "P/B": "pb",
    "EV/EBITDA": "ev_ebitda",
    "EV/SALES": "ev_sales",
    "PEG Ratio": "peg",
    "Revenue Growth YoY (%)": "revenue_growth",
    "EPS Growth YoY (%)": "eps_growth",
    "Net Income Growth": "net_income_growth",
    "OCF Growth": "ocf_growth",
    "Debt/Equity": "debt_equity",
    "Debt/Assets": "debt_assets",
    "Interest Coverage Ratio": "interest_coverage",
    "Current Ratio": "current_ratio",
    "Quick Ratio": "quick_ratio"
}


def load_financial_data(path):
    df = pd.read_excel(path)

    df = df.rename(columns=COLUMN_MAP)

    df["year"] = pd.to_datetime(df["year"]).dt.year

    numeric_cols = [
        "roe", "roa", "roic", "gross_margin", "operating_margin",
        "ocf_ni", "fcf", "asset_turnover", "inventory_turnover",
        "ar_turnover", "pe", "pb", "ev_ebitda", "ev_sales", "peg",
        "revenue_growth", "eps_growth", "net_income_growth",
        "ocf_growth", "debt_equity", "debt_assets",
        "interest_coverage", "current_ratio", "quick_ratio"
    ]

    for col in numeric_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    if "company" not in df.columns:
        df["company"] = df["ticker"]

    if "sector" not in df.columns:
        df["sector"] = "Unknown"

    return df
