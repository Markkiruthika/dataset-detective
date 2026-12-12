
import pandas as pd
import numpy as np


def profile_dataset(df):
    """Generate a high-level dataset profile."""
    return {
        "rows": int(df.shape[0]),
        "columns": int(df.shape[1]),
        "total_cells": int(df.size),
        "missing_cells": int(df.isna().sum().sum()),
        "duplicate_rows": int(df.duplicated().sum()),
        "memory_usage_bytes": int(df.memory_usage(deep=True).sum()),
        "column_names": list(df.columns.astype(str)),
        "data_types": {
            str(col): str(dtype)
            for col, dtype in df.dtypes.items()
        }
    }


def detect_missing_values(df):
    """Find missing values in each column."""
    result = []

    for column in df.columns:
        count = int(df[column].isna().sum())
        if count:
            result.append({
                "column": str(column),
                "missing_count": count,
                "missing_percentage": round(count / len(df) * 100, 2)
                if len(df) else 0
            })

    return result


def detect_duplicates(df):
    """Find duplicate rows and duplicated values in individual columns."""
    duplicate_row_positions = [
        int(position + 1)
        for position, is_duplicate in enumerate(
            df.duplicated(keep=False)
        )
        if is_duplicate
    ]

    duplicate_columns = []

    for column in df.columns:
        duplicated_count = int(df[column].duplicated(keep=False).sum())

        if duplicated_count:
            duplicate_columns.append({
                "column": str(column),
                "duplicated_values_count": duplicated_count
            })

    return {
        "duplicate_row_numbers": duplicate_row_positions,
        "duplicate_row_count": int(df.duplicated().sum()),
        "duplicate_columns": duplicate_columns
    }


def detect_outliers(df):
    """Detect numeric outliers using the IQR method."""
    findings = []

    numeric_columns = df.select_dtypes(include=np.number).columns

    for column in numeric_columns:
        values = df[column].dropna()

        if len(values) < 4:
            continue

        q1 = values.quantile(0.25)
        q3 = values.quantile(0.75)
        iqr = q3 - q1

        if iqr == 0:
            continue

        lower_bound = q1 - 1.5 * iqr
        upper_bound = q3 + 1.5 * iqr

        mask = (df[column] < lower_bound) | (df[column] > upper_bound)
        positions = [
            int(position + 1)
            for position, is_outlier in enumerate(mask.fillna(False))
            if is_outlier
        ]

        if positions:
            findings.append({
                "column": str(column),
                "outlier_count": len(positions),
                "row_numbers": positions,
                "lower_bound": round(float(lower_bound), 3),
                "upper_bound": round(float(upper_bound), 3)
            })

    return findings


def detect_category_inconsistencies(df):
    """Detect text categories differing only by case or extra whitespace."""
    findings = []

    text_columns = df.select_dtypes(include=["object", "string"]).columns

    for column in text_columns:
        values = df[column].dropna().astype(str)
        groups = {}

        for value in values.unique():
            normalized = " ".join(value.split()).casefold()
            groups.setdefault(normalized, set()).add(value)

        for variants in groups.values():
            if len(variants) > 1:
                findings.append({
                    "column": str(column),
                    "variants": sorted(variants)
                })

    return findings


def statistical_profile(df):
    """Return descriptive statistics for numeric and categorical columns."""
    numeric = df.describe().round(2).transpose()

    categorical_rows = []

    for column in df.select_dtypes(
        include=["object", "string", "category"]
    ).columns:
        categorical_rows.append({
            "column": str(column),
            "unique_values": int(df[column].nunique()),
            "most_frequent": (
                str(df[column].mode().iloc[0])
                if not df[column].mode().empty else None
            ),
            "most_frequent_count": (
                int(df[column].value_counts().iloc[0])
                if not df[column].value_counts().empty else 0
            )
        })

    return {
        "numeric_statistics": numeric,
        "categorical_statistics": categorical_rows
    }


def analyze_dataset(df):
    """Run all analysis functions and return a unified result."""
    if not isinstance(df, pd.DataFrame):
        raise TypeError("Input must be a pandas DataFrame.")

    if df.empty:
        raise ValueError("The uploaded dataset is empty.")

    return {
        "profile": profile_dataset(df),
        "missing_values": detect_missing_values(df),
        "duplicates": detect_duplicates(df),
        "outliers": detect_outliers(df),
        "category_inconsistencies": detect_category_inconsistencies(df),
        "statistics": statistical_profile(df)
    }
