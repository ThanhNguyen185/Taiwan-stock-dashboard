import yfinance as yf


def fetch_sector_for_ticker(ticker):
    try:
        info = yf.Ticker(ticker).info
        return info.get("sector", "Unknown")
    except Exception:
        return "Unknown"


def add_sector_from_yfinance(df):
    df = df.copy()
    tickers = df["ticker"].dropna().astype(str).unique().tolist()

    sector_map = {}
    for ticker in tickers:
        sector_map[ticker] = fetch_sector_for_ticker(ticker)

    df["sector"] = df["ticker"].map(sector_map).fillna("Unknown")
    return df


def get_latest_snapshot(df):
    latest_df = (
        df.sort_values(["ticker", "year"])
        .groupby("ticker")
        .tail(1)
        .reset_index(drop=True)
    )

    return latest_df


def get_company_history(df, ticker):
    return df[df["ticker"] == ticker].sort_values("year")


def add_rolling_metrics(df):
    df = df.copy()
    # đảm bảo dữ liệu được sắp theo thời gian
    df = df.sort_values(["ticker", "year"])
    # ROE trung bình 5 năm
    df["roe_5y_avg"] = (
        df.groupby("ticker")["roe"]
        .transform(lambda x: x.rolling(5, min_periods=1).mean())
    )
    # ROIC trung bình 3 năm
    df["roic_3y_avg"] = (
        df.groupby("ticker")["roic"]
        .transform(lambda x: x.rolling(3, min_periods=1).mean())
    )
    return df
