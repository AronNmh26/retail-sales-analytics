"""Visualization utilities for sales analysis."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict

import matplotlib.pyplot as plt
import numpy as np
import seaborn as sns


def visualize_data(results: Dict[str, Any], output_dir: str) -> None:
    """Create and save the required sales visualizations.

    Args:
        results: Analysis result dictionary.
        output_dir: Directory where plot images will be saved.
    """
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)

    sns.set_theme(style="whitegrid")

    monthly_trend = results["monthly_trend"]
    revenue_by_category = results["revenue_by_category"]
    cleaned_df = results["cleaned_data"]

    # Monthly revenue trend with moving average for smoothed signal.
    plt.figure(figsize=(12, 6))
    sns.lineplot(data=monthly_trend, x="date", y="monthly_revenue", marker="o", label="Monthly Revenue")
    sns.lineplot(data=monthly_trend, x="date", y="moving_avg_3m", label="3-Month Moving Average")
    plt.title("Monthly Revenue Trend")
    plt.xlabel("Month")
    plt.ylabel("Revenue")
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig(out / "monthly_revenue_trend.png", dpi=300)
    plt.close()

    plt.figure(figsize=(10, 6))
    sns.barplot(
        data=revenue_by_category,
        x="category",
        y="revenue",
        hue="category",
        palette="viridis",
        legend=False,
    )
    plt.title("Category vs Revenue")
    plt.xlabel("Category")
    plt.ylabel("Revenue")
    plt.xticks(rotation=25)
    plt.tight_layout()
    plt.savefig(out / "category_vs_revenue.png", dpi=300)
    plt.close()

    plt.figure(figsize=(8, 6))
    corr = cleaned_df.select_dtypes(include=[np.number]).corr(numeric_only=True)
    sns.heatmap(corr, annot=True, cmap="coolwarm", fmt=".2f", square=True)
    plt.title("Correlation Matrix")
    plt.tight_layout()
    plt.savefig(out / "correlation_heatmap.png", dpi=300)
    plt.close()

    plt.figure(figsize=(12, 6))
    sns.boxplot(
        data=cleaned_df,
        x="category",
        y="revenue",
        hue="category",
        palette="Set2",
        legend=False,
    )
    plt.title("Sales Distribution by Category")
    plt.xlabel("Category")
    plt.ylabel("Revenue")
    plt.xticks(rotation=25)
    plt.tight_layout()
    plt.savefig(out / "sales_distribution_by_category.png", dpi=300)
    plt.close()
