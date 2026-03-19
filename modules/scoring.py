from modules.filters import (
    canslim_score,
    moat_score,
    quant_score,
    cashflow_score,
    resilient_value_score,
    hidden_champions_score,
)


def score_stocks(df):
    df = df.copy()

    df = canslim_score(df)
    df = moat_score(df)
    df = quant_score(df)
    df = cashflow_score(df)
    df = resilient_value_score(df)
    df = hidden_champions_score(df)

    df["total_score"] = (
        df["canslim_score"] +
        df["moat_score"] +
        df["quant_score"] +
        df["cashflow_score"] +
        df["resilient_value_score"] +
        df["hidden_champions_score"]
    )

    def reco(x):
        if x >= 28:
            return "Strong Buy"
        elif x >= 20:
            return "Buy"
        elif x >= 12:
            return "Hold"
        else:
            return "Avoid"

    df["recommendation"] = df["total_score"].apply(reco)

    return df
