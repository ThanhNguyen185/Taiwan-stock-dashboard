from datetime import datetime
from zoneinfo import ZoneInfo

import pandas as pd
import yfinance as yf

TAIWAN_TZ = ZoneInfo("Asia/Taipei")


def market_open():
    now = datetime.now(TAIWAN_TZ)
    weekday = now.weekday()  # 0=Mon, 6=Sun
    current_minutes = now.hour * 60 + now.minute

    market_open_minutes = 9 * 60
    market_close_minutes = 13 * 60 + 30

    return weekday < 5 and market_open_minutes <= current_minutes <= market_close_minutes


def _safe_float(value):
    try:
        if value is None or pd.isna(value):
            return None
        return float(value)
    except Exception:
        return None


def _fetch_from_fast_info(stock):
    try:
        info = stock.fast_info
    except Exception:
        return None, None

    price = _safe_float(info.get("lastPrice"))
    previous_close = _safe_float(info.get("previousClose"))

    return price, previous_close


def _fetch_from_history(stock):
    try:
        hist = stock.history(period="5d", interval="1d", auto_adjust=False)
    except Exception:
        return None, None

    if hist is None or hist.empty or "Close" not in hist.columns:
        return None, None

    closes = hist["Close"].dropna()

    if closes.empty:
        return None, None

    price = _safe_float(closes.iloc[-1])
    previous_close = _safe_float(closes.iloc[-2]) if len(closes) >= 2 else None

    return price, previous_close


def _fetch_single_ticker(ticker, now_str, is_open):
    try:
        stock = yf.Ticker(str(ticker).strip())

        price, previous_close = _fetch_from_fast_info(stock)

        if price is None:
            hist_price, hist_prev_close = _fetch_from_history(stock)
            price = hist_price if price is None else price
            previous_close = hist_prev_close if previous_close is None else previous_close

        change_pct = None
        if price is not None and previous_close not in (None, 0):
            change_pct = (price - previous_close) / previous_close * 100

        return {
            "ticker": str(ticker),
            "price": round(price, 2) if price is not None else None,
            "change_pct": round(change_pct, 2) if change_pct is not None else None,
            "timestamp": now_str,
            "data_mode": "realtime" if is_open else "end-of-day",
            "market_status": "OPEN" if is_open else "CLOSED"
        }

    except Exception:
        return {
            "ticker": str(ticker),
            "price": None,
            "change_pct": None,
            "timestamp": now_str,
            "data_mode": "error",
            "market_status": "OPEN" if is_open else "CLOSED"
        }


def get_price_snapshot(tickers):
    now = datetime.now(TAIWAN_TZ)
    now_str = now.strftime("%Y-%m-%d %H:%M:%S")
    is_open = market_open()

    columns = [
        "ticker",
        "price",
        "change_pct",
        "timestamp",
        "data_mode",
        "market_status"
    ]

    if not tickers:
        return pd.DataFrame(columns=columns)

    clean_tickers = []
    for t in tickers:
        if t is None:
            continue
        t = str(t).strip()
        if t:
            clean_tickers.append(t)

    if not clean_tickers:
        return pd.DataFrame(columns=columns)

    rows = [_fetch_single_ticker(t, now_str, is_open) for t in clean_tickers]

    return pd.DataFrame(rows, columns=columns)
