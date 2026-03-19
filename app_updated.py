import math

import pandas as pd
import streamlit as st

from modules.charts import (
    sector_heatmap,
    growth_vs_valuation,
    ranking_chart,
    financial_trend,
)
from modules.data_loader import load_financial_data
from modules.filters import STRATEGY_RULES
from modules.preprocess import (
    get_latest_snapshot,
    get_company_history,
    add_rolling_metrics,
    add_sector_from_yfinance,
)
from modules.price_service import get_price_snapshot
from modules.scoring import score_stocks

# =========================================================
# PAGE CONFIG
# =========================================================
st.set_page_config(
    page_title="Taiwan Stock Screener Dashboard",
    layout="wide",
    initial_sidebar_state="expanded",
)

# =========================================================
# CUSTOM CSS
# =========================================================
st.markdown(
    """
    <style>
    .block-container {
        padding-top: 1rem;
        padding-bottom: 1rem;
    }

    div[data-testid="stDataFrame"] iframe {
        border-radius: 10px;
    }

    [data-testid="stDataFrame"] tbody tr:hover {
        background-color: #1e293b !important;
    }

    .card {
        background: #111827;
        border: 1px solid rgba(255,255,255,0.08);
        border-radius: 14px;
        padding: 14px 16px;
    }

    .section-title {
        font-size: 1.15rem;
        font-weight: 700;
        margin-top: 0.4rem;
        margin-bottom: 0.8rem;
    }

    .muted {
        color: #94a3b8;
        font-size: 0.9rem;
    }

    .badge-strong-buy {
        display: inline-block;
        background: #16a34a;
        color: white;
        padding: 4px 10px;
        border-radius: 999px;
        font-weight: 700;
        font-size: 0.85rem;
    }

    .badge-buy {
        display: inline-block;
        background: #22c55e;
        color: white;
        padding: 4px 10px;
        border-radius: 999px;
        font-weight: 700;
        font-size: 0.85rem;
    }

    .badge-hold {
        display: inline-block;
        background: #eab308;
        color: black;
        padding: 4px 10px;
        border-radius: 999px;
        font-weight: 700;
        font-size: 0.85rem;
    }

    .badge-avoid {
        display: inline-block;
        background: #ef4444;
        color: white;
        padding: 4px 10px;
        border-radius: 999px;
        font-weight: 700;
        font-size: 0.85rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# =========================================================
# CONSTANTS
# =========================================================
MODE_STRATEGY = "Strategy Screener"
MODE_FREE = "Custom Screener"

SCORE_INFO = {
    "CANSLIM": {"score_col": "canslim_score", "threshold": 3},
    "MOAT": {"score_col": "moat_score", "threshold": 4},
    "QUANT": {"score_col": "quant_score", "threshold": 3},
    "CASHFLOW": {"score_col": "cashflow_score", "threshold": 4},
    "RESILIENT_VALUE": {"score_col": "resilient_value_score", "threshold": 4},
    "HIDDEN_CHAMPIONS": {"score_col": "hidden_champions_score", "threshold": 4},
}
PERCENT_FIELDS = {
    "roe", "roa", "roic",
    "roe_5y_avg", "roic_3y_avg",
    "gross_margin", "operating_margin",
    "revenue_growth", "eps_growth", "net_income_growth", "ocf_growth",
    "change_pct",
}

FREE_FILTER_EXCLUDE = {
    "rank",
    "price",
    "change_pct",
}


# =========================================================
# CACHE
# =========================================================
@st.cache_data
def load_data():
    df = load_financial_data("data/financial_dataset.xlsx")
    df = add_rolling_metrics(df)
    df = add_sector_from_yfinance(df)
    return df


@st.cache_data(ttl=300)
def load_price_data(tickers):
    return get_price_snapshot(list(tickers))


@st.cache_data(ttl=300)
def load_all_price_data(all_tickers):
    return get_price_snapshot(list(all_tickers))


# =========================================================
# HELPERS
# =========================================================
def format_threshold_value(field: str, value: float):
    if pd.isna(value):
        return ""

    if field in PERCENT_FIELDS:
        return f"{value * 100:.2f}%"

    if field == "price":
        return f"{value:,.0f}"

    return f"{value:.2f}"


def build_rule_header(rule: dict):
    field = rule["field"]
    label = rule["label"]
    threshold = rule["threshold"]
    kind = rule["kind"]

    operator = ">=" if kind == "min" else "<="
    threshold_text = format_threshold_value(field, threshold)

    return f"{label} ({operator} {threshold_text})"


def is_rule_pass(value, rule: dict):
    if pd.isna(value):
        return False

    threshold = rule["threshold"]
    if rule["kind"] == "min":
        return value >= threshold
    return value <= threshold


def style_rule_cell(value, rule: dict):
    if pd.isna(value):
        return ""

    passed = is_rule_pass(value, rule)

    if passed:
        return "background-color: #dcfce7; color: #166534; font-weight: 600;"
    return "background-color: #fee2e2; color: #991b1b; font-weight: 600;"


def format_metric_value(field, value):
    if pd.isna(value):
        return ""

    if field == "price":
        return f"{value:,.0f}"

    if field in PERCENT_FIELDS:
        return f"{value * 100:.2f}%"

    return f"{value:.2f}"


def get_field_range(df: pd.DataFrame, field: str):
    s = pd.to_numeric(df[field], errors="coerce").dropna()
    if s.empty:
        return None, None
    min_v = float(s.min())
    max_v = float(s.max())
    if math.isclose(min_v, max_v):
        max_v = min_v + 1e-6
    return min_v, max_v


def slider_step(min_v: float, max_v: float, field: str):
    if field in PERCENT_FIELDS:
        return 0.01
    span = max_v - min_v
    if span <= 1:
        return 0.01
    if span <= 10:
        return 0.05
    return 0.1


def get_strategy_default_range(df: pd.DataFrame, rule: dict):
    field = rule["field"]
    threshold = float(rule["threshold"])
    min_v, max_v = get_field_range(df, field)

    if min_v is None:
        return None

    if rule["kind"] == "min":
        low = max(min_v, threshold)
        high = max_v
    else:
        low = min_v
        high = min(max_v, threshold)

    if low > high:
        low, high = min_v, max_v

    return (float(low), float(high), float(min_v), float(max_v))


def apply_range_filter(df: pd.DataFrame, field: str, selected_range: tuple):
    low, high = selected_range
    return df[(df[field] >= low) & (df[field] <= high)]


def apply_strategy_score_fallback(df: pd.DataFrame, strategy: str):
    score_col = SCORE_INFO[strategy]["score_col"]
    threshold = SCORE_INFO[strategy]["threshold"]

    filtered = df[df[score_col] > threshold].copy()

    if filtered.empty:
        filtered = df.sort_values(
            by=[score_col, "total_score"],
            ascending=[False, False]
        ).head(20).copy()
        return filtered, True

    return filtered, False


def format_sector_html(sector: str):
    if pd.isna(sector):
        return ""
    color_map = {
        "Technology": "#38bdf8",
        "Semiconductors": "#38bdf8",
        "Financial Services": "#a78bfa",
        "Financial": "#a78bfa",
        "Industrial": "#f59e0b",
        "Healthcare": "#34d399",
        "Consumer Defensive": "#f97316",
        "Energy": "#ef4444",
        "Real Estate": "#f472b6",
        "Communication Services": "#22c55e",
        "Unknown": "#94a3b8",
    }
    color = color_map.get(str(sector), "#60a5fa")
    return f"<span style='color:{color}; font-weight:700'>{sector}</span>"


def format_recommendation_html(val: str):
    if val == "Strong Buy":
        return "<span class='badge-strong-buy'>Strong Buy</span>"
    if val == "Buy":
        return "<span class='badge-buy'>Buy</span>"
    if val == "Hold":
        return "<span class='badge-hold'>Hold</span>"
    return "<span class='badge-avoid'>Avoid</span>"


def build_strategy_value_table(df: pd.DataFrame, strategy: str):
    rules = STRATEGY_RULES[strategy]
    score_col = SCORE_INFO[strategy]["score_col"]

    raw_df = pd.DataFrame()
    display_df = pd.DataFrame()

    raw_df["Ticker"] = df["ticker"]
    display_df["Ticker"] = df["ticker"]

    if "company" in df.columns:
        raw_df["Company"] = df["company"]
        display_df["Company"] = df["company"]

    for rule in rules:
        field = rule["field"]

        if field not in df.columns:
            continue

        col_name = build_rule_header(rule)

        raw_df[col_name] = df[field]
        display_df[col_name] = df[field].apply(lambda x: format_metric_value(field, x))

    if score_col in df.columns:
        raw_df["Strategy Score"] = df[score_col]
        display_df["Strategy Score"] = df[score_col]

    if "total_score" in df.columns:
        raw_df["Total Score"] = df["total_score"]
        display_df["Total Score"] = df["total_score"]

    return raw_df, display_df


def style_strategy_table(raw_df: pd.DataFrame, display_df: pd.DataFrame, strategy: str):
    rules = STRATEGY_RULES[strategy]

    styler = display_df.style

    for rule in rules:
        col_name = build_rule_header(rule)

        if col_name not in raw_df.columns:
            continue

        def apply_rule_style(col, rule=rule, raw_series=raw_df[col_name]):
            return [style_rule_cell(v, rule) for v in raw_series]

        styler = styler.apply(
            apply_rule_style,
            subset=[col_name],
            axis=0
        )

    if "Strategy Score" in display_df.columns:
        styler = styler.apply(
            lambda col: ["background-color: #dbeafe; color: #1d4ed8; font-weight: 700;"] * len(col),
            subset=["Strategy Score"],
            axis=0
        )

    if "Total Score" in display_df.columns:
        styler = styler.apply(
            lambda col: ["background-color: #ede9fe; color: #5b21b6; font-weight: 700;"] * len(col),
            subset=["Total Score"],
            axis=0
        )

    return styler

    # Style nhẹ cho score
    if "Strategy Score" in display_df.columns:
        styler = styler.apply(
            lambda col: ["background-color: #dbeafe; color: #1d4ed8; font-weight: 700;"] * len(col),
            subset=["Strategy Score"],
            axis=0
        )

    if "Total Score" in display_df.columns:
        styler = styler.apply(
            lambda col: ["background-color: #ede9fe; color: #5b21b6; font-weight: 700;"] * len(col),
            subset=["Total Score"],
            axis=0
        )

    return styler


def build_display_table(df: pd.DataFrame, strategy: str, active_mode: str, custom_visible_cols=None):
    rename_map = {
        "rank": "Rank",
        "ticker": "Ticker",
        "company": "Company",
        "sector": "Sector",
        "sector_tag": "Sector Tag",
        "price": "Price",
        "change_pct": "Change %",
        "year": "Year",
        "roe": "ROE",
        "roa": "ROA",
        "roic": "ROIC",
        "roe_5y_avg": "ROE (5Y)",
        "roic_3y_avg": "ROIC (3Y)",
        "gross_margin": "Gross Margin",
        "operating_margin": "Operating Margin",
        "revenue_growth": "Revenue Growth",
        "eps_growth": "EPS Growth",
        "net_income_growth": "Net Income Growth",
        "ocf_growth": "OCF Growth",
        "debt_equity": "Debt/Equity",
        "peg": "PEG",
        "fcf": "FCF",
        "total_score": "Total Score",
        "score_bar": "Score Bar",
        "recommendation": "Recommendation",
        "recommendation_badge": "Recommendation Badge",
        "canslim_score": "CANSLIM Score",
        "moat_score": "MOAT Score",
        "quant_score": "QUANT Score",
        "cashflow_score": "CASHFLOW Score",
        "resilient_value_score": "RESILIENT VALUE Score",
        "hidden_champions_score": "HIDDEN CHAMPIONS Score",
        "market_status": "Market Status",
        "data_mode": "Data Mode",
        "timestamp": "Timestamp",
    }

    if active_mode == MODE_STRATEGY:
        score_col = SCORE_INFO[strategy]["score_col"]

        base_cols = [
            "rank",
            "ticker",
            "company",
            "sector",
            "price",
            "change_pct",
            "roe_5y_avg",
            "roic_3y_avg",
            "revenue_growth",
            "eps_growth",
            "debt_equity",
            "peg",
            score_col,
            "total_score",
            "recommendation",
        ]
        cols = [c for c in base_cols if c in df.columns]
        display = df[cols].copy()

        if "sector" in display.columns:
            display["sector_tag"] = display["sector"]

        if "recommendation" in display.columns:
            display["recommendation_badge"] = display["recommendation"]

        max_score = display["total_score"].max() if "total_score" in display.columns else 1
        max_score = max(max_score, 1)
        display["score_bar"] = display["total_score"] / max_score if "total_score" in display.columns else 0

        display = display.rename(columns=rename_map)
        # Format price có dấu phẩy
        if "price" in display.columns:
            display["price"] = display["price"].apply(
                lambda x: f"{x:,.0f}" if pd.notna(x) else ""
            )
        return display

    # ===== CUSTOM / FREE SCREENER =====
    exclude_cols = {
        "canslim_score",
        "moat_score",
        "quant_score",
        "total_score",
        "recommendation",
        "market_status",
        "data_mode",
        "timestamp",
    }

    preferred_order = [
        "rank",
        "ticker",
        "company",
        "sector",
        "price",
        "change_pct",
        "year",
        "roe",
        "roa",
        "roic",
        "roe_5y_avg",
        "roic_3y_avg",
        "gross_margin",
        "operating_margin",
        "revenue_growth",
        "eps_growth",
        "net_income_growth",
        "ocf_growth",
        "debt_equity",
        "peg",
        "fcf",
    ]

    ordered_cols = [c for c in preferred_order if c in df.columns and c not in exclude_cols]
    remaining_cols = [c for c in df.columns if c not in ordered_cols and c not in exclude_cols]

    final_cols = ordered_cols + remaining_cols

    if custom_visible_cols is not None:
        final_cols = [c for c in final_cols if
                      c in custom_visible_cols or c in {"rank", "ticker", "company", "sector", "price", "change_pct"}]

    display = df[final_cols].copy()
    display = display.rename(columns=rename_map)
    return display


def search_filter(df: pd.DataFrame, keyword: str):
    if not keyword or not keyword.strip():
        return df
    keyword = keyword.strip().lower()

    mask = df["ticker"].astype(str).str.lower().str.contains(keyword, na=False)

    if "company" in df.columns:
        mask = mask | df["company"].astype(str).str.lower().str.contains(keyword, na=False)

    if "sector" in df.columns:
        mask = mask | df["sector"].astype(str).str.lower().str.contains(keyword, na=False)
    return df[mask].copy()


def get_display_label(field: str):
    label_map = {
        "rank": "Rank",
        "ticker": "Ticker",
        "company": "Company",
        "sector": "Sector",
        "price": "Price",
        "change_pct": "Change %",
        "year": "Year",
        "roe": "ROE",
        "roa": "ROA",
        "roic": "ROIC",
        "roe_5y_avg": "ROE (5Y)",
        "roic_3y_avg": "ROIC (3Y)",
        "gross_margin": "Gross Margin",
        "operating_margin": "Operating Margin",
        "revenue_growth": "Revenue Growth",
        "eps_growth": "EPS Growth",
        "net_income_growth": "Net Income Growth",
        "ocf_growth": "OCF Growth",
        "debt_equity": "Debt/Equity",
        "peg": "PEG",
        "fcf": "FCF",
    }
    return label_map.get(field, field)


# =========================================================
# LOAD DATA
# =========================================================
df = load_data()
latest = get_latest_snapshot(df)

if latest.empty:
    st.error("Không có dữ liệu snapshot mới nhất để phân tích.")
    st.stop()

scored = score_stocks(latest)

if scored.empty:
    st.error("Không thể tính điểm cho dữ liệu hiện tại.")
    st.stop()
all_tickers = scored["ticker"].dropna().astype(str).unique().tolist()
all_prices = load_all_price_data(tuple(sorted(all_tickers)))
# =========================================================
# HEADER
# =========================================================
st.title("📈 Taiwan Stock Screener Dashboard")
st.caption("Strategy-based equity screening with CANSLIM, MOAT, QUANT and Custom Screener")

# =========================================================
# TOP NAV
# =========================================================
top_col1, top_col2 = st.columns([1.6, 1])

with top_col1:
    selected_tab = st.segmented_control(
        "Investment Strategy",
        [
            "Custom Screener",
            "CANSLIM",
            "MOAT",
            "QUANT",
            "CASHFLOW",
            "RESILIENT_VALUE",
            "HIDDEN_CHAMPIONS",
        ],
        default="CANSLIM",
    )

with top_col2:
    st.empty()

if selected_tab == "Custom Screener":
    active_mode = MODE_FREE
    strategy = "CANSLIM"  # giữ an toàn cho các hàm đang cần strategy
    score_col = "total_score"
    strategy_rules = []
else:
    active_mode = MODE_STRATEGY
    strategy = selected_tab
    score_col = SCORE_INFO[strategy]["score_col"]
    strategy_rules = STRATEGY_RULES[strategy]
custom_visible_cols = None
# =========================================================
# SIDEBAR FILTERS
# =========================================================
st.sidebar.title("Filters")

search_text = st.sidebar.text_input("Search ticker / company / sector", "")

if active_mode == MODE_STRATEGY:
    st.sidebar.subheader(f"{strategy} Parameters")
    st.sidebar.caption("Screening Result chỉ cần đạt ngưỡng điểm chiến lược để hiển thị.")

    strategy_ranges = {}
    strategy_filter_enabled = st.sidebar.toggle(
        "Bật lọc thêm theo từng tiêu chí",
        value=False
    )

    # Bước 1: chỉ cần đạt ngưỡng score là vào Screening Result
    filtered, used_fallback = apply_strategy_score_fallback(scored, strategy)

    # Bước 2: nếu người dùng muốn, mới lọc thêm theo từng tiêu chí
    if strategy_filter_enabled:
        for rule in strategy_rules:
            field = rule["field"]

            if field not in scored.columns:
                continue

            default_info = get_strategy_default_range(scored, rule)
            if default_info is None:
                continue

            low, high, min_v, max_v = default_info
            step = slider_step(min_v, max_v, field)

            selected = st.sidebar.slider(
                label=rule["label"],
                min_value=float(min_v),
                max_value=float(max_v),
                value=(float(low), float(high)),
                step=float(step),
                key=f"strategy_{strategy}_{field}",
            )
            strategy_ranges[field] = selected

        for field, selected_range in strategy_ranges.items():
            filtered = apply_range_filter(filtered, field, selected_range)

    if used_fallback:
        st.warning(
            "Không có cổ phiếu nào đạt ngưỡng điểm chiến lược. "
            "Hệ thống đang hiển thị các mã có điểm cao nhất."
        )

else:
    st.sidebar.subheader("Dataset Filters")
    st.sidebar.caption("Custom Screener hiển thị toàn bộ biến số của dataset.")

    free_ranges = {}
    custom_visible_cols = set()
    numeric_cols = scored.select_dtypes(include="number").columns.tolist()
    numeric_cols = [c for c in numeric_cols if c not in FREE_FILTER_EXCLUDE]

    custom_visible_cols.update({"rank", "ticker", "company", "sector", "price", "change_pct"})

    for col in numeric_cols:
        min_v, max_v = get_field_range(scored, col)
        if min_v is None:
            continue

        step = slider_step(min_v, max_v, col)

        check_col, slider_col = st.sidebar.columns([0.18, 0.82])

        with check_col:
            enabled = st.checkbox(
                "",
                value=True,
                key=f"enable_free_{col}",
                help=f"Bật/tắt bộ lọc và cột hiển thị cho biến {col}"
            )

        with slider_col:
            selected = st.slider(
                label=get_display_label(col),
                min_value=float(min_v),
                max_value=float(max_v),
                value=(float(min_v), float(max_v)),
                step=float(step),
                key=f"free_{col}",
                disabled=not enabled,
            )

        if enabled:
            free_ranges[col] = selected
            custom_visible_cols.add(col)
        else:
            free_ranges[col] = (float(min_v), float(max_v))

    filtered = scored.copy()
    for col, selected_range in free_ranges.items():
        if col in custom_visible_cols:
            filtered = apply_range_filter(filtered, col, selected_range)
if filtered.empty:
    st.warning("Không có cổ phiếu phù hợp với điều kiện lọc hiện tại.")
    st.stop()

if active_mode == MODE_FREE:
    filtered = filtered.sort_values(
        by=["ticker"],
        ascending=[True]
    ).reset_index(drop=True)
else:
    filtered = filtered.sort_values(
        by=[score_col, "total_score"],
        ascending=[False, False]
    ).reset_index(drop=True)

filtered["rank"] = filtered.index + 1

# =========================================================
# PRICE DATA
# =========================================================
tickers = filtered["ticker"].dropna().astype(str).unique().tolist()

if not tickers:
    st.error("Không có mã cổ phiếu hợp lệ để lấy dữ liệu giá.")
    st.stop()

if all_prices.empty:
    filtered["price"] = None
    filtered["change_pct"] = None
    filtered["timestamp"] = None
    filtered["data_mode"] = None
    filtered["market_status"] = None
    result = filtered.copy()
else:
    filtered["ticker"] = filtered["ticker"].astype(str)
    prices = all_prices[all_prices["ticker"].astype(str).isin(tickers)].copy()
    prices["ticker"] = prices["ticker"].astype(str)
    result = filtered.merge(prices, on="ticker", how="left")

result["price"] = result["price"].fillna(0)
result["change_pct"] = result["change_pct"].fillna(0)

# =========================================================
# MARKET INFO
# =========================================================
market_status = result["market_status"].iloc[0] if "market_status" in result.columns else "Unknown"
data_mode = result["data_mode"].iloc[0] if "data_mode" in result.columns else "Unknown"
timestamp = result["timestamp"].iloc[0] if "timestamp" in result.columns else "Unknown"

st.info(
    f"Market {market_status} | "
    f"Data mode {data_mode} | "
    f"Last update {timestamp}"
)

# =========================================================
# SUMMARY METRICS
# =========================================================
if active_mode == MODE_FREE:
    m1, m2, m3 = st.columns(3)

    with m1:
        st.metric("Stocks Displayed", len(result))

    with m2:
        st.metric("Screening Mode", "Custom")

    with m3:
        avg_change = result["change_pct"].mean() if "change_pct" in result.columns else 0
        st.metric("Average Price Change (%)", f"{avg_change:.2f}")
else:
    m1, m2, m3, m4 = st.columns(4)

    with m1:
        st.metric("Stocks Displayed", len(result))

    with m2:
        st.metric("Top Strategy Score", int(result[score_col].max()) if score_col in result.columns else 0)

    with m3:
        st.metric("Top Total Score", int(result["total_score"].max()) if "total_score" in result.columns else 0)

    with m4:
        avg_change = result["change_pct"].mean() if "change_pct" in result.columns else 0
        st.metric("Average Price Change (%)", f"{avg_change:.2f}")
# =========================================================
# MODE DESCRIPTION
# =========================================================
if active_mode == MODE_FREE:
    st.caption(
        "Trang Custom Screener hiển thị danh sách các mã chứng khoán thỏa mãn Filters tự điều chỉnh "
        "và không thực hiện đánh giá/chấm điểm."
    )
elif strategy == "CANSLIM":
    st.caption(
        'Chiến lược CAN SLIM (Tăng trưởng bùng nổ) - điều chỉnh theo chu kỳ bán dẫn. '
        'Được phát triển bởi William O\'Neil, CAN SLIM là "kim chỉ nam" cho những ai săn lùng các cổ phiếu công nghệ.'
    )
elif strategy == "MOAT":
    st.caption(
        'Chiến lược Moat & Value (Pháo đài kinh tế). '
        'Warren Buffett ưu tiên các doanh nghiệp có "hào kinh tế" rộng lớn. '
        'Ở Đài Loan, điều này thể hiện qua biên lợi nhuận gộp (Gross Margin).'
    )
elif strategy == "QUANT":
    st.caption(
        'Chiến lược Quantitative Screening - tận dụng dữ liệu đặc thù. '
        'Bên cạnh các chiến lược truyền thống, thị trường Đài Loan phát triển mạnh phương pháp sàng lọc định lượng '
        'nhờ lợi thế công bố doanh thu hàng tháng và dữ liệu giao dịch minh bạch.'
    )
elif strategy == "CASHFLOW":
    st.caption(
        "Chiến lược Cash Flow Compounder (Tăng trưởng bằng dòng tiền thật). "
        "Tập trung vào các doanh nghiệp có lợi nhuận được hỗ trợ bởi dòng tiền thực, "
        "nợ thấp và hiệu quả vận hành ổn định. Phù hợp với thị trường Đài Loan, nơi "
        "sự khác biệt giữa tăng trưởng kế toán và tăng trưởng tiền mặt đặc biệt quan trọng "
        "trong các ngành công nghệ, điện tử và sản xuất."
    )
elif strategy == "RESILIENT_VALUE":
    st.caption(
        "Chiến lược Taiwan Resilient Value (Giá hợp lý - nền tảng bền). "
        "Sàng lọc các doanh nghiệp có định giá vừa phải, tăng trưởng còn duy trì và "
        "rủi ro tài chính trong tầm kiểm soát. Cách tiếp cận này phù hợp với thị trường "
        "Đài Loan, nơi nhiều doanh nghiệp chất lượng cao không rẻ tuyệt đối, nên cần kết hợp "
        "định giá với tăng trưởng và độ bền dòng tiền."
    )
elif strategy == "HIDDEN_CHAMPIONS":
    st.caption(
        "Chiến lược Taiwan Hidden Champions (Nhà vô địch ngách). "
        "Tìm kiếm các doanh nghiệp có hiệu quả tài sản cao, biên lợi nhuận tốt và "
        "cấu trúc tài chính lành mạnh. Phù hợp với thị trường Đài Loan, nơi nhiều doanh nghiệp "
        "quy mô vừa nhưng giữ vai trò quan trọng trong chuỗi cung ứng điện tử, bán dẫn và công nghiệp chính xác."
    )
# =========================================================
# RESULT TABLE
# =========================================================
st.markdown('<div class="section-title">Screening Result</div>', unsafe_allow_html=True)

display_df = build_display_table(
    result,
    strategy,
    active_mode,
    custom_visible_cols=custom_visible_cols if active_mode == MODE_FREE else None
)

column_config = {}

if active_mode == MODE_STRATEGY:
    if "Score Bar" in display_df.columns:
        column_config["Score Bar"] = st.column_config.ProgressColumn(
            "Score Bar",
            min_value=0.0,
            max_value=1.0,
            format="%.0f%%",
        )

    if "Recommendation Badge" in display_df.columns:
        column_config["Recommendation Badge"] = st.column_config.TextColumn("Recommendation Badge")

    if "Sector Tag" in display_df.columns:
        column_config["Sector Tag"] = st.column_config.TextColumn("Sector Tag")

st.dataframe(
    display_df,
    use_container_width=True,
    hide_index=True,
    column_config=column_config,
)

# =========================================================
# BADGE / TAG LEGEND
# =========================================================
if active_mode == MODE_STRATEGY:
    legend_col1, legend_col2 = st.columns([1, 2])

    with legend_col1:
        st.markdown("**Recommendation Legend**")
        st.markdown(
            """
            <div style="display:flex; gap:8px; flex-wrap:wrap;">
                <span class="badge-strong-buy">Strong Buy</span>
                <span class="badge-buy">Buy</span>
                <span class="badge-hold">Hold</span>
                <span class="badge-avoid">Avoid</span>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with legend_col2:
        if "sector" in result.columns:
            sector_tags_html = " ".join(
                format_sector_html(s) for s in sorted(result["sector"].dropna().astype(str).unique().tolist())[:10]
            )
            st.markdown("**Sector Tags**")
            st.markdown(sector_tags_html, unsafe_allow_html=True)

# =========================================================
# STRATEGY CRITERIA TABLE
# =========================================================
if active_mode == MODE_STRATEGY:
    st.markdown('<div class="section-title">Strategy Criteria Table</div>', unsafe_allow_html=True)
    st.caption("Tiêu đề cột hiển thị kèm điều kiện. Ô màu xanh là đạt tiêu chí, ô màu đỏ là chưa đạt.")

    raw_criteria_df, display_criteria_df = build_strategy_value_table(result, strategy)
    styled_criteria_df = style_strategy_table(raw_criteria_df, display_criteria_df, strategy)

    st.dataframe(
        styled_criteria_df,
        use_container_width=True,
        hide_index=True
    )

# =========================================================
# CHARTS
# =========================================================
chart1, chart2 = st.columns(2)

with chart1:
    try:
        st.plotly_chart(sector_heatmap(result), use_container_width=True)
    except Exception as e:
        st.warning(f"Không thể hiển thị sector heatmap: {e}")

with chart2:
    try:
        st.plotly_chart(
            growth_vs_valuation(result, size_col=score_col),
            use_container_width=True
        )
    except Exception as e:
        st.warning(f"Không thể hiển thị biểu đồ Growth vs Valuation: {e}")

st.markdown('<div class="section-title">Top Stocks Ranking</div>', unsafe_allow_html=True)
try:
    st.plotly_chart(
        ranking_chart(result, score_col=score_col),
        use_container_width=True
    )
except TypeError:
    st.plotly_chart(
        ranking_chart(result),
        use_container_width=True
    )
except Exception as e:
    st.warning(f"Không thể hiển thị biểu đồ xếp hạng: {e}")

# =========================================================
# COMPANY DETAIL
# =========================================================
st.markdown('<div class="section-title">Company Detail</div>', unsafe_allow_html=True)

ticker_options = result["ticker"].dropna().astype(str).tolist()

if ticker_options:
    ticker = st.selectbox("Select Company", ticker_options)
    selected_row = result[result["ticker"] == ticker]

    if not selected_row.empty:
        selected_row = selected_row.iloc[0]

        if active_mode == MODE_FREE:
            d1, d2 = st.columns(2)

            with d1:
                st.metric("Price", f"{selected_row['price']:,.0f}" if pd.notna(selected_row["price"]) else "N/A")

            with d2:
                st.metric(
                    "Change %",
                    f"{selected_row['change_pct']:,.2f}%"
                    if pd.notna(selected_row["change_pct"]) else "N/A"
                )
        else:
            d1, d2, d3, d4 = st.columns(4)

            with d1:
                st.metric("Price", f"{selected_row['price']:,.0f}" if pd.notna(selected_row["price"]) else "N/A")

            with d2:
                st.metric(
                    "Change %",
                    f"{selected_row['change_pct']:,.2f}%"
                    if pd.notna(selected_row["change_pct"]) else "N/A"
                )

            with d3:
                st.metric(
                    "Strategy Score",
                    int(selected_row[score_col]) if pd.notna(selected_row[score_col]) else 0
                )

            with d4:
                st.markdown("Recommendation")
                st.markdown(
                    format_recommendation_html(selected_row["recommendation"]),
                    unsafe_allow_html=True,
                )

    history = get_company_history(df, ticker)

    if history is None or history.empty:
        st.warning("Không có dữ liệu lịch sử cho doanh nghiệp này.")
    else:
        try:
            st.subheader("Financial Trend")
            st.plotly_chart(financial_trend(history), use_container_width=True)
        except Exception as e:
            st.warning(f"Không thể hiển thị biểu đồ xu hướng tài chính: {e}")
else:
    st.warning("Không có mã cổ phiếu để lựa chọn.")
