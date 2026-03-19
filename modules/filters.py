STRATEGY_RULES = {
    "CANSLIM": [
        {
            "label": "ROE (5Y Avg)",
            "field": "roe_5y_avg",
            "threshold": 0.15,
            "kind": "min",
        },
        {
            "label": "EPS Growth",
            "field": "eps_growth",
            "threshold": 0.20,
            "kind": "min",
        },
        {
            "label": "Revenue Growth",
            "field": "revenue_growth",
            "threshold": 0.20,
            "kind": "min",
        },
        {
            "label": "Operating Margin",
            "field": "operating_margin",
            "threshold": 0.15,
            "kind": "min",
        },
        {
            "label": "OCF / NI",
            "field": "ocf_ni",
            "threshold": 1.0,
            "kind": "min",
        },
        {
            "label": "Debt / Equity",
            "field": "debt_equity",
            "threshold": 0.5,
            "kind": "max",
        },
    ],

    "MOAT": [
        {
            "label": "ROE (5Y Avg)",
            "field": "roe_5y_avg",
            "threshold": 0.15,
            "kind": "min",
        },
        {
            "label": "ROIC (3Y Avg)",
            "field": "roic_3y_avg",
            "threshold": 0.15,
            "kind": "min",
        },
        {
            "label": "Gross Margin",
            "field": "gross_margin",
            "threshold": 0.35,
            "kind": "min",
        },
        {
            "label": "Operating Margin",
            "field": "operating_margin",
            "threshold": 0.12,
            "kind": "min",
        },
        {
            "label": "Free Cash Flow",
            "field": "fcf",
            "threshold": 0,
            "kind": "min",
        },
        {
            "label": "OCF / NI",
            "field": "ocf_ni",
            "threshold": 1.0,
            "kind": "min",
        },
        {
            "label": "EV / EBITDA",
            "field": "ev_ebitda",
            "threshold": 12,
            "kind": "max",
        },
        {
            "label": "Debt / Equity",
            "field": "debt_equity",
            "threshold": 0.5,
            "kind": "max",
        },
    ],

    "QUANT": [
        {
            "label": "Revenue Growth",
            "field": "revenue_growth",
            "threshold": 0.15,
            "kind": "min",
        },
        {
            "label": "PEG",
            "field": "peg",
            "threshold": 1.5,
            "kind": "max",
        },
        {
            "label": "Current Ratio",
            "field": "current_ratio",
            "threshold": 1.5,
            "kind": "min",
        },
        {
            "label": "EPS Growth",
            "field": "eps_growth",
            "threshold": 0.20,
            "kind": "min",
        },
        {
            "label": "Debt / Equity",
            "field": "debt_equity",
            "threshold": 0.8,
            "kind": "max",
        },
        {
            "label": "Free Cash Flow",
            "field": "fcf",
            "threshold": 0,
            "kind": "min",
        },
    ],
    "CASHFLOW": [
        {
            "label": "ROE (5Y Avg)",
            "field": "roe_5y_avg",
            "threshold": 0.12,
            "kind": "min",
        },
        {
            "label": "ROIC (3Y Avg)",
            "field": "roic_3y_avg",
            "threshold": 0.12,
            "kind": "min",
        },
        {
            "label": "Operating Margin",
            "field": "operating_margin",
            "threshold": 0.10,
            "kind": "min",
        },
        {
            "label": "OCF / NI",
            "field": "ocf_ni",
            "threshold": 1.0,
            "kind": "min",
        },
        {
            "label": "Free Cash Flow",
            "field": "fcf",
            "threshold": 0.03,
            "kind": "min",
        },
        {
            "label": "OCF Growth",
            "field": "ocf_growth",
            "threshold": 0.05,
            "kind": "min",
        },
        {
            "label": "EPS Growth",
            "field": "eps_growth",
            "threshold": 0.08,
            "kind": "min",
        },
        {
            "label": "Debt / Equity",
            "field": "debt_equity",
            "threshold": 0.50,
            "kind": "max",
        },
    ],

    "RESILIENT_VALUE": [
        {
            "label": "PEG",
            "field": "peg",
            "threshold": 1.20,
            "kind": "max",
        },
        {
            "label": "EV / EBITDA",
            "field": "ev_ebitda",
            "threshold": 12.0,
            "kind": "max",
        },
        {
            "label": "Revenue Growth",
            "field": "revenue_growth",
            "threshold": 0.08,
            "kind": "min",
        },
        {
            "label": "EPS Growth",
            "field": "eps_growth",
            "threshold": 0.10,
            "kind": "min",
        },
        {
            "label": "Net Income Growth",
            "field": "net_income_growth",
            "threshold": 0.08,
            "kind": "min",
        },
        {
            "label": "Current Ratio",
            "field": "current_ratio",
            "threshold": 1.50,
            "kind": "min",
        },
        {
            "label": "OCF / NI",
            "field": "ocf_ni",
            "threshold": 1.0,
            "kind": "min",
        },
        {
            "label": "Debt / Equity",
            "field": "debt_equity",
            "threshold": 0.60,
            "kind": "max",
        },
    ],

    "HIDDEN_CHAMPIONS": [
        {
            "label": "ROA",
            "field": "roa",
            "threshold": 0.08,
            "kind": "min",
        },
        {
            "label": "ROIC",
            "field": "roic",
            "threshold": 0.10,
            "kind": "min",
        },
        {
            "label": "Gross Margin",
            "field": "gross_margin",
            "threshold": 0.25,
            "kind": "min",
        },
        {
            "label": "Operating Margin",
            "field": "operating_margin",
            "threshold": 0.10,
            "kind": "min",
        },
        {
            "label": "Revenue Growth",
            "field": "revenue_growth",
            "threshold": 0.08,
            "kind": "min",
        },
        {
            "label": "OCF / NI",
            "field": "ocf_ni",
            "threshold": 1.0,
            "kind": "min",
        },
        {
            "label": "Free Cash Flow",
            "field": "fcf",
            "threshold": 0.02,
            "kind": "min",
        },
        {
            "label": "Debt / Equity",
            "field": "debt_equity",
            "threshold": 0.40,
            "kind": "max",
        },
    ],
}


def canslim_score(df):
    df = df.copy()

    df["canslim_score"] = 0
    df["canslim_score"] += (df["roe_5y_avg"] >= 0.15).astype(int)
    df["canslim_score"] += (df["eps_growth"] >= 0.20).astype(int)
    df["canslim_score"] += (df["revenue_growth"] >= 0.20).astype(int)
    df["canslim_score"] += (df["operating_margin"] >= 0.15).astype(int)
    df["canslim_score"] += (df["ocf_ni"] >= 1.0).astype(int)
    df["canslim_score"] += (df["debt_equity"] <= 0.5).astype(int)

    return df


def moat_score(df):
    df = df.copy()

    df["moat_score"] = 0
    df["moat_score"] += (df["roe_5y_avg"] >= 0.15).astype(int)
    df["moat_score"] += (df["roic_3y_avg"] >= 0.15).astype(int)
    df["moat_score"] += (df["gross_margin"] >= 0.35).astype(int)
    df["moat_score"] += (df["operating_margin"] >= 0.12).astype(int)
    df["moat_score"] += (df["fcf"] >= 0).astype(int)
    df["moat_score"] += (df["ocf_ni"] >= 1.0).astype(int)
    df["moat_score"] += ((df["ev_ebitda"] <= 12)).astype(int)
    df["moat_score"] += (df["debt_equity"] <= 0.5).astype(int)

    return df


def quant_score(df):
    df = df.copy()

    df["quant_score"] = 0
    df["quant_score"] += (df["revenue_growth"] >= 0.15).astype(int)
    df["quant_score"] += (df["peg"] <= 1.5).astype(int)
    df["quant_score"] += (df["current_ratio"] >= 1.5).astype(int)
    df["quant_score"] += (df["eps_growth"] >= 0.20).astype(int)
    df["quant_score"] += (df["debt_equity"] <= 0.8).astype(int)
    df["quant_score"] += (df["fcf"] >= 0).astype(int)

    return df


def cashflow_score(df):
    df = df.copy()

    df["cashflow_score"] = 0
    df["cashflow_score"] += (df["roe_5y_avg"] >= 0.12).astype(int)
    df["cashflow_score"] += (df["roic_3y_avg"] >= 0.12).astype(int)
    df["cashflow_score"] += (df["operating_margin"] >= 0.10).astype(int)
    df["cashflow_score"] += (df["ocf_ni"] >= 1.0).astype(int)
    df["cashflow_score"] += (df["fcf"] >= 0.03).astype(int)
    df["cashflow_score"] += (df["ocf_growth"] >= 0.05).astype(int)
    df["cashflow_score"] += (df["eps_growth"] >= 0.08).astype(int)
    df["cashflow_score"] += (df["debt_equity"] <= 0.50).astype(int)

    return df


def resilient_value_score(df):
    df = df.copy()

    df["resilient_value_score"] = 0
    df["resilient_value_score"] += (df["peg"] <= 1.20).astype(int)
    df["resilient_value_score"] += (df["ev_ebitda"] <= 12.0).astype(int)
    df["resilient_value_score"] += (df["revenue_growth"] >= 0.08).astype(int)
    df["resilient_value_score"] += (df["eps_growth"] >= 0.10).astype(int)
    df["resilient_value_score"] += (df["net_income_growth"] >= 0.08).astype(int)
    df["resilient_value_score"] += (df["current_ratio"] >= 1.50).astype(int)
    df["resilient_value_score"] += (df["ocf_ni"] >= 1.0).astype(int)
    df["resilient_value_score"] += (df["debt_equity"] <= 0.60).astype(int)

    return df


def hidden_champions_score(df):
    df = df.copy()

    df["hidden_champions_score"] = 0
    df["hidden_champions_score"] += (df["roa"] >= 0.08).astype(int)
    df["hidden_champions_score"] += (df["roic"] >= 0.10).astype(int)
    df["hidden_champions_score"] += (df["gross_margin"] >= 0.25).astype(int)
    df["hidden_champions_score"] += (df["operating_margin"] >= 0.10).astype(int)
    df["hidden_champions_score"] += (df["revenue_growth"] >= 0.08).astype(int)
    df["hidden_champions_score"] += (df["ocf_ni"] >= 1.0).astype(int)
    df["hidden_champions_score"] += (df["fcf"] >= 0.02).astype(int)
    df["hidden_champions_score"] += (df["debt_equity"] <= 0.40).astype(int)

    return df
