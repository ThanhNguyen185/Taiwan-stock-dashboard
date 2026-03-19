import plotly.express as px


def sector_heatmap(df):
    plot_df = df.copy()

    if plot_df.empty or "sector" not in plot_df.columns:
        return px.treemap(title="Sector Distribution")

    data = plot_df.groupby("sector", dropna=False).size().reset_index(name="count")
    data["sector"] = data["sector"].fillna("Unknown")

    fig = px.treemap(
        data,
        path=["sector"],
        values="count",
        title="Sector Distribution"
    )

    fig.update_layout(margin=dict(t=50, l=10, r=10, b=10))
    return fig


def growth_vs_valuation(df, size_col="total_score"):
    plot_df = df.copy()

    required_cols = ["peg", "revenue_growth", "sector", "ticker"]
    missing_cols = [col for col in required_cols if col not in plot_df.columns]

    if missing_cols:
        raise ValueError(f"Thiếu các cột cần thiết cho biểu đồ scatter: {missing_cols}")

    if size_col not in plot_df.columns:
        size_col = "total_score" if "total_score" in plot_df.columns else None

    plot_df = plot_df.dropna(subset=["peg", "revenue_growth"])
    plot_df = plot_df[plot_df["peg"] > 0].copy()

    hover_data = {}
    for col in [
        "company", "roe_5y_avg", "roic_3y_avg", "eps_growth",
        "price", "change_pct", "recommendation", "total_score"
    ]:
        if col in plot_df.columns:
            hover_data[col] = True

    scatter_kwargs = dict(
        data_frame=plot_df,
        x="peg",
        y="revenue_growth",
        color="sector",
        hover_name="ticker",
        hover_data=hover_data,
        title="Growth vs Valuation"
    )

    if size_col is not None:
        scatter_kwargs["size"] = size_col

    fig = px.scatter(**scatter_kwargs)

    fig.update_layout(
        xaxis_title="PEG Ratio",
        yaxis_title="Revenue Growth",
        legend_title="Sector",
        margin=dict(t=50, l=10, r=10, b=10)
    )

    return fig


def ranking_chart(df, score_col="total_score"):
    plot_df = df.copy()

    if score_col not in plot_df.columns:
        if "total_score" in plot_df.columns:
            score_col = "total_score"
        elif "canslim_score" in plot_df.columns:
            score_col = "canslim_score"
        elif "moat_score" in plot_df.columns:
            score_col = "moat_score"
        elif "quant_score" in plot_df.columns:
            score_col = "quant_score"
        else:
            raise ValueError("Không tìm thấy cột điểm phù hợp để vẽ biểu đồ xếp hạng.")

    if "ticker" not in plot_df.columns:
        raise ValueError("Thiếu cột 'ticker' để vẽ biểu đồ xếp hạng.")

    plot_df = plot_df.sort_values(score_col, ascending=False).head(10).copy()

    color_col = "recommendation" if "recommendation" in plot_df.columns else None

    bar_kwargs = dict(
        data_frame=plot_df,
        x="ticker",
        y=score_col,
        title="Top Stock Ranking",
        hover_data=[col for col in ["company", "sector", "total_score"] if col in plot_df.columns]
    )

    if color_col is not None:
        bar_kwargs["color"] = color_col

    fig = px.bar(**bar_kwargs)

    fig.update_layout(
        xaxis_title="Ticker",
        yaxis_title=score_col.replace("_", " ").title(),
        margin=dict(t=50, l=10, r=10, b=10)
    )

    return fig


def financial_trend(df):
    plot_df = df.copy()

    required_cols = ["year"]
    missing_cols = [col for col in required_cols if col not in plot_df.columns]
    if missing_cols:
        raise ValueError(f"Thiếu cột bắt buộc cho biểu đồ xu hướng tài chính: {missing_cols}")

    y_cols = [col for col in ["revenue_growth", "eps_growth", "net_income_growth"] if col in plot_df.columns]

    if not y_cols:
        raise ValueError("Không có cột tăng trưởng phù hợp để vẽ biểu đồ xu hướng tài chính.")

    plot_df = plot_df.sort_values("year")

    fig = px.line(
        plot_df,
        x="year",
        y=y_cols,
        title="Financial Growth Trend",
        markers=True
    )

    fig.update_layout(
        xaxis_title="Year",
        yaxis_title="Growth",
        margin=dict(t=50, l=10, r=10, b=10)
    )

    return fig
