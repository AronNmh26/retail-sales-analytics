"""Business analysis pipeline for sales data."""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Any, Dict

import pandas as pd

try:
    # Works when running as a package: py -m src.analysis
    from .data_loader import clean_data, load_data, save_cleaned_data
    from .visualization import visualize_data
except ImportError:
    # Works when running as a script: py src/analysis.py
    from data_loader import clean_data, load_data, save_cleaned_data
    from visualization import visualize_data


def analyze_data(df: pd.DataFrame) -> Dict[str, Any]:
    """Compute core KPIs, trends, and performance summaries.

    Args:
        df: Cleaned sales dataframe.

    Returns:
        Dictionary containing metrics, grouped outputs, and helper tables.
    """
    total_revenue = float(df["revenue"].sum())
    total_profit = float(df["profit"].sum())
    profit_margin = (total_profit / total_revenue * 100.0) if total_revenue else 0.0

    revenue_by_category = (
        df.groupby("category", as_index=False)["revenue"].sum().sort_values("revenue", ascending=False)
    )
    revenue_by_region = (
        df.groupby("region", as_index=False)["revenue"].sum().sort_values("revenue", ascending=False)
    )
    revenue_by_segment = (
        df.groupby("segment", as_index=False)["revenue"].sum().sort_values("revenue", ascending=False)
    )

    monthly_trend = (
        df.set_index("date")
        .resample("MS")["revenue"]
        .sum()
        .reset_index()
        .rename(columns={"revenue": "monthly_revenue"})
    )
    monthly_trend["moving_avg_3m"] = (
        monthly_trend["monthly_revenue"].rolling(window=3, min_periods=1).mean()
    )
    monthly_trend["mom_growth_pct"] = monthly_trend["monthly_revenue"].pct_change() * 100

    yearly_trend = (
        df.set_index("date")
        .resample("YS")["revenue"]
        .sum()
        .reset_index()
        .rename(columns={"revenue": "yearly_revenue"})
    )

    product_revenue = (
        df.groupby("product", as_index=False)["revenue"].sum().sort_values("revenue", ascending=False)
    )
    top_10_products = product_revenue.head(10)
    worst_10_products = product_revenue.tail(10).sort_values("revenue", ascending=True)

    region_profit = (
        df.groupby("region", as_index=False)["profit"].sum().sort_values("profit", ascending=False)
    )
    most_profitable_region = region_profit.iloc[0] if not region_profit.empty else None

    return {
        "total_revenue": total_revenue,
        "total_profit": total_profit,
        "profit_margin": profit_margin,
        "revenue_by_category": revenue_by_category,
        "revenue_by_region": revenue_by_region,
        "revenue_by_segment": revenue_by_segment,
        "monthly_trend": monthly_trend,
        "yearly_trend": yearly_trend,
        "top_10_products": top_10_products,
        "worst_10_products": worst_10_products,
        "most_profitable_region": most_profitable_region,
        "cleaned_data": df,
    }


def _currency(value: float) -> str:
    """Format value as currency."""
    return f"${value:,.2f}"


def print_insights(results: Dict[str, Any]) -> None:
    """Print clear business insights, anomalies, and recommendations."""
    print("\n=== Executive Business Insights ===")
    print(f"Total revenue: {_currency(results['total_revenue'])}")
    print(f"Total profit: {_currency(results['total_profit'])}")
    print(f"Profit margin: {results['profit_margin']:.2f}%")

    category_top = results["revenue_by_category"].iloc[0]
    region_top = results["revenue_by_region"].iloc[0]
    segment_top = results["revenue_by_segment"].iloc[0]

    print(
        "Top category by revenue: "
        f"{category_top['category']} ({_currency(float(category_top['revenue']))})"
    )
    print(
        "Top region by revenue: "
        f"{region_top['region']} ({_currency(float(region_top['revenue']))})"
    )
    print(
        "Top segment by revenue: "
        f"{segment_top['segment']} ({_currency(float(segment_top['revenue']))})"
    )

    most_profitable_region = results["most_profitable_region"]
    if most_profitable_region is not None:
        print(
            "Most profitable region: "
            f"{most_profitable_region['region']} "
            f"({_currency(float(most_profitable_region['profit']))} profit)"
        )

    monthly = results["monthly_trend"]
    peak = monthly.loc[monthly["monthly_revenue"].idxmax()]
    trough = monthly.loc[monthly["monthly_revenue"].idxmin()]
    print(
        f"Peak month: {peak['date'].strftime('%Y-%m')} "
        f"with {_currency(float(peak['monthly_revenue']))}"
    )
    print(
        f"Lowest month: {trough['date'].strftime('%Y-%m')} "
        f"with {_currency(float(trough['monthly_revenue']))}"
    )

    growth = monthly["mom_growth_pct"].dropna()
    if not growth.empty:
        print(
            f"Largest MoM growth: {growth.max():.2f}% | Sharpest MoM decline: {growth.min():.2f}%"
        )

    print("\nTop 10 products by revenue:")
    print(results["top_10_products"].to_string(index=False))

    print("\nWorst-performing products by revenue:")
    print(results["worst_10_products"].to_string(index=False))

    print("\nRecommendations:")
    print("1. Invest more in top categories and high-performing segments.")
    print("2. Review weak products for pricing, bundling, or replacement decisions.")
    print("3. Replicate go-to-market tactics from the most profitable region.")
    print("4. Use the moving average trend to improve monthly forecasting.")


def run_pipeline(input_path: str, cleaned_output: str, plots_dir: str) -> Dict[str, Any]:
    """Run full ETL, analysis, insight generation, and plotting workflow."""
    raw = load_data(input_path)
    cleaned = clean_data(raw)
    results = analyze_data(cleaned)
    save_cleaned_data(cleaned, cleaned_output)
    visualize_data(results, plots_dir)
    print_insights(results)
    return results


def main() -> None:
    """CLI entrypoint for running the analysis workflow."""
    parser = argparse.ArgumentParser(description="Professional sales analysis project")
    parser.add_argument(
        "--input",
        default=str(Path("data") / "sales_data.csv"),
        help="Input CSV file path",
    )
    parser.add_argument(
        "--cleaned-output",
        default=str(Path("outputs") / "cleaned_data.csv"),
        help="Path to save cleaned CSV",
    )
    parser.add_argument(
        "--plots-dir",
        default=str(Path("outputs") / "plots"),
        help="Directory to save generated plots",
    )
    args = parser.parse_args()

    try:
        run_pipeline(args.input, args.cleaned_output, args.plots_dir)
        print("\nPipeline completed successfully.")
        print(f"Cleaned data saved to: {args.cleaned_output}")
        print(f"Plots saved to: {args.plots_dir}")
    except FileNotFoundError as exc:
        print(f"File error: {exc}")
    except ValueError as exc:
        print(f"Data validation error: {exc}")
    except (OSError, RuntimeError) as exc:
        print(f"Unexpected runtime error: {exc}")


if __name__ == "__main__":
    main()
