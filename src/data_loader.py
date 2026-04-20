"""Data loading and cleaning utilities for sales analysis."""

from __future__ import annotations

from pathlib import Path
from typing import Optional

import pandas as pd


REQUIRED_COLUMNS = ["date", "category", "region", "product", "revenue", "profit", "segment"]


def load_data(file_path: str) -> pd.DataFrame:
    """Load sales data from a CSV file.

    Args:
        file_path: Path to CSV file.

    Returns:
        Raw dataframe.

    Raises:
        FileNotFoundError: If the file does not exist.
        ValueError: If the file is empty or malformed.
    """
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"Input file not found: {path}")

    try:
        df = pd.read_csv(path)
    except pd.errors.EmptyDataError as exc:
        raise ValueError(f"Input file is empty: {path}") from exc
    except pd.errors.ParserError as exc:
        raise ValueError(f"Input file cannot be parsed: {path}") from exc

    if df.empty:
        raise ValueError(f"Input file has no rows: {path}")

    return df


def _standardize_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Normalize column names to lower snake-like format."""
    updated = df.copy()
    updated.columns = [
        str(col).strip().lower().replace(" ", "_").replace("-", "_") for col in updated.columns
    ]
    return updated


def _infer_date_column(df: pd.DataFrame) -> Optional[str]:
    """Infer a candidate date column when exact name is unavailable."""
    for col in df.columns:
        if "date" in col:
            return col
    return None


def _map_synonyms(df: pd.DataFrame) -> pd.DataFrame:
    """Map common column synonyms to required names."""
    updated = df.copy()
    synonym_map = {
        "order_date": "date",
        "transaction_date": "date",
        "sales": "revenue",
        "sale": "revenue",
        "product_name": "product",
    }

    for source, target in synonym_map.items():
        if source in updated.columns and target not in updated.columns:
            updated = updated.rename(columns={source: target})

    return updated


def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    """Clean and validate sales dataset.

    Cleaning strategy:
    - Standardize and map columns
    - Remove duplicate records
    - Parse dates and coerce numeric metrics
    - Fill missing values with robust defaults
    - Enforce required columns and valid dtypes

    Args:
        df: Raw input dataframe.

    Returns:
        Cleaned dataframe.

    Raises:
        ValueError: If required columns are missing or no usable data remains.
    """
    updated = _standardize_columns(df)
    updated = _map_synonyms(updated)

    if "date" not in updated.columns:
        inferred = _infer_date_column(updated)
        if inferred:
            updated = updated.rename(columns={inferred: "date"})

    missing_columns = [col for col in REQUIRED_COLUMNS if col not in updated.columns]
    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}. Required columns: {REQUIRED_COLUMNS}"
        )

    original_rows = len(updated)
    updated = updated.drop_duplicates().copy()
    duplicate_count = original_rows - len(updated)

    updated["date"] = pd.to_datetime(updated["date"], errors="coerce")

    for numeric_col in ["revenue", "profit"]:
        updated[numeric_col] = pd.to_numeric(updated[numeric_col], errors="coerce")
        median_value = updated[numeric_col].median()
        if pd.isna(median_value):
            median_value = 0.0
        updated[numeric_col] = updated[numeric_col].fillna(median_value)

    for category_col in ["category", "region", "product", "segment"]:
        mode = updated[category_col].mode(dropna=True)
        fallback = mode.iloc[0] if not mode.empty else "Unknown"
        updated[category_col] = updated[category_col].fillna(fallback).astype(str).str.strip()
        updated[category_col] = updated[category_col].replace({"": "Unknown"})

    invalid_dates = int(updated["date"].isna().sum())
    if invalid_dates:
        updated = updated.dropna(subset=["date"]).copy()

    if not pd.api.types.is_datetime64_any_dtype(updated["date"]):
        raise ValueError("Date column validation failed.")
    if not pd.api.types.is_numeric_dtype(updated["revenue"]):
        raise ValueError("Revenue column validation failed.")
    if not pd.api.types.is_numeric_dtype(updated["profit"]):
        raise ValueError("Profit column validation failed.")

    if updated.empty:
        raise ValueError("No valid rows remain after cleaning.")

    print(f"Removed duplicates: {duplicate_count}")
    print(f"Rows dropped for invalid date parsing: {invalid_dates}")

    return updated


def save_cleaned_data(df: pd.DataFrame, output_path: str) -> None:
    """Save cleaned dataframe to CSV."""
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=False)
