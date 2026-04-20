"""Build a SQLite analytics database from cleaned sales data."""

from __future__ import annotations

import sqlite3
import sys
from pathlib import Path

import pandas as pd

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from src.data_loader import clean_data, load_data, save_cleaned_data


DATA_PATH = Path("data") / "sales_data.csv"
CLEANED_PATH = Path("outputs") / "cleaned_data.csv"
DB_PATH = Path("outputs") / "sales_analytics.db"


def _prepare_cleaned_data() -> pd.DataFrame:
    """Load and clean source CSV, then persist cleaned output."""
    raw_df = load_data(str(DATA_PATH))
    cleaned_df = clean_data(raw_df)
    save_cleaned_data(cleaned_df, str(CLEANED_PATH))
    return cleaned_df


def _build_analytics_views(conn: sqlite3.Connection) -> None:
    """Create SQL views used by dashboard and analysis workflows."""
    conn.executescript(
        """
        DROP VIEW IF EXISTS v_revenue_by_category;
        DROP VIEW IF EXISTS v_revenue_by_region;
        DROP VIEW IF EXISTS v_revenue_by_segment;
        DROP VIEW IF EXISTS v_monthly_trend;
        DROP VIEW IF EXISTS v_product_performance;

        CREATE VIEW v_revenue_by_category AS
        SELECT category, ROUND(SUM(revenue), 2) AS total_revenue
        FROM sales_cleaned
        GROUP BY category
        ORDER BY total_revenue DESC;

        CREATE VIEW v_revenue_by_region AS
        SELECT region, ROUND(SUM(revenue), 2) AS total_revenue, ROUND(SUM(profit), 2) AS total_profit
        FROM sales_cleaned
        GROUP BY region
        ORDER BY total_profit DESC;

        CREATE VIEW v_revenue_by_segment AS
        SELECT segment, ROUND(SUM(revenue), 2) AS total_revenue
        FROM sales_cleaned
        GROUP BY segment
        ORDER BY total_revenue DESC;

        CREATE VIEW v_monthly_trend AS
        SELECT
            strftime('%Y-%m', date) AS year_month,
            ROUND(SUM(revenue), 2) AS monthly_revenue,
            ROUND(SUM(profit), 2) AS monthly_profit
        FROM sales_cleaned
        GROUP BY year_month
        ORDER BY year_month;

        CREATE VIEW v_product_performance AS
        SELECT
            product,
            ROUND(SUM(revenue), 2) AS total_revenue,
            ROUND(SUM(profit), 2) AS total_profit
        FROM sales_cleaned
        GROUP BY product
        ORDER BY total_revenue DESC;
        """
    )


def build_database() -> None:
    """Create SQLite database and populate analytical tables/views."""
    cleaned_df = _prepare_cleaned_data()

    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    with sqlite3.connect(DB_PATH) as conn:
        cleaned_df.to_sql("sales_cleaned", conn, if_exists="replace", index=False)
        _build_analytics_views(conn)

    print(f"Database created: {DB_PATH}")
    print("Table created: sales_cleaned")
    print("Views created: v_revenue_by_category, v_revenue_by_region, v_revenue_by_segment,")
    print("               v_monthly_trend, v_product_performance")


if __name__ == "__main__":
    build_database()
