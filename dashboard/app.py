"""Streamlit dashboard for sales analytics."""

from __future__ import annotations

import sqlite3
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st


ROOT_DIR = Path(__file__).resolve().parents[1]
DB_PATH = ROOT_DIR / "outputs" / "sales_analytics.db"


@st.cache_data
def load_table(query: str, params: tuple = ()) -> pd.DataFrame:
    """Execute a SQL query and return a dataframe."""
    with sqlite3.connect(DB_PATH) as conn:
        return pd.read_sql_query(query, conn, params=params)


def main() -> None:
    """Render dashboard UI and charts."""
    st.set_page_config(page_title="Sales Analytics Dashboard", layout="wide")
    st.title("Sales Analytics Dashboard")
    st.caption("Interactive view on cleaned sales data powered by SQLite + Streamlit")

    if not DB_PATH.exists():
        st.error("Database not found. Run: py sql/create_sales_db.py")
        st.stop()

    sales_df = load_table("SELECT * FROM sales_cleaned")

    st.sidebar.header("Filters")
    categories = st.sidebar.multiselect(
        "Category",
        sorted(sales_df["category"].dropna().unique()),
        default=sorted(sales_df["category"].dropna().unique()),
    )
    regions = st.sidebar.multiselect(
        "Region",
        sorted(sales_df["region"].dropna().unique()),
        default=sorted(sales_df["region"].dropna().unique()),
    )
    segments = st.sidebar.multiselect(
        "Segment",
        sorted(sales_df["segment"].dropna().unique()),
        default=sorted(sales_df["segment"].dropna().unique()),
    )

    filtered_df = sales_df[
        sales_df["category"].isin(categories)
        & sales_df["region"].isin(regions)
        & sales_df["segment"].isin(segments)
    ].copy()

    if filtered_df.empty:
        st.warning("No data available for selected filters.")
        st.stop()

    total_revenue = float(filtered_df["revenue"].sum())
    total_profit = float(filtered_df["profit"].sum())
    margin = (total_profit / total_revenue * 100.0) if total_revenue else 0.0

    c1, c2, c3 = st.columns(3)
    c1.metric("Total Revenue", f"${total_revenue:,.2f}")
    c2.metric("Total Profit", f"${total_profit:,.2f}")
    c3.metric("Profit Margin", f"{margin:.2f}%")

    monthly = (
        filtered_df.assign(date=pd.to_datetime(filtered_df["date"]))
        .set_index("date")
        .resample("MS")["revenue"]
        .sum()
        .reset_index()
        .rename(columns={"revenue": "monthly_revenue"})
    )
    monthly["moving_avg_3m"] = monthly["monthly_revenue"].rolling(window=3, min_periods=1).mean()

    revenue_by_category = (
        filtered_df.groupby("category", as_index=False)["revenue"].sum().sort_values("revenue", ascending=False)
    )
    revenue_by_region = (
        filtered_df.groupby("region", as_index=False)["profit"].sum().sort_values("profit", ascending=False)
    )
    product_performance = (
        filtered_df.groupby("product", as_index=False)[["revenue", "profit"]]
        .sum()
        .sort_values("revenue", ascending=False)
    )

    trend_fig = px.line(
        monthly,
        x="date",
        y=["monthly_revenue", "moving_avg_3m"],
        markers=True,
        title="Monthly Revenue Trend",
        labels={"value": "Revenue", "date": "Month", "variable": "Series"},
    )

    cat_fig = px.bar(
        revenue_by_category,
        x="category",
        y="revenue",
        color="category",
        title="Category vs Revenue",
        labels={"category": "Category", "revenue": "Revenue"},
    )

    region_fig = px.bar(
        revenue_by_region,
        x="region",
        y="profit",
        color="region",
        title="Most Profitable Regions",
        labels={"region": "Region", "profit": "Profit"},
    )

    corr = filtered_df[["revenue", "profit"]].corr()
    heatmap_fig = px.imshow(
        corr,
        text_auto=True,
        color_continuous_scale="RdBu",
        title="Correlation Matrix",
        aspect="auto",
    )

    left, right = st.columns(2)
    left.plotly_chart(trend_fig, use_container_width=True)
    right.plotly_chart(cat_fig, use_container_width=True)

    left2, right2 = st.columns(2)
    left2.plotly_chart(region_fig, use_container_width=True)
    right2.plotly_chart(heatmap_fig, use_container_width=True)

    st.subheader("Top 10 Products by Revenue")
    st.dataframe(product_performance.head(10), use_container_width=True)

    st.subheader("Worst Performing Products")
    st.dataframe(product_performance.sort_values("revenue", ascending=True).head(10), use_container_width=True)


if __name__ == "__main__":
    main()
