
import pytest
import pandas as pd

from src.analyzer import (
    analyze_dataset,
    detect_duplicates,
    detect_missing_values,
    detect_outliers,
    profile_dataset,
    statistical_profile,
)


@pytest.fixture
def sample_df():
    return pd.DataFrame({
        "ID": [1, 2, 2, 4, 5],
        "Name": ["Arun", "Priya", "Priya", "Ravi", "Meena"],
        "Age": [21, 22, 22, None, 150],
        "Marks": [85, 90, 90, 78, None],
        "Department": [
            "IT", "Computer Science", "computer science", "IT", "Commerce"
        ],
    })


def test_dataset_profile(sample_df):
    result = profile_dataset(sample_df)
    assert result["rows"] == 5
    assert result["columns"] == 5


def test_missing_values_detection(sample_df):
    result = detect_missing_values(sample_df)
    assert result is not None


def test_duplicate_detection(sample_df):
    result = detect_duplicates(sample_df)
    assert result is not None


def test_outlier_detection(sample_df):
    result = detect_outliers(sample_df)
    assert result is not None


def test_statistical_profile(sample_df):
    result = statistical_profile(sample_df)
    assert result is not None


def test_complete_analysis(sample_df):
    result = analyze_dataset(sample_df)

    expected_sections = {
        "profile",
        "missing_values",
        "duplicates",
        "outliers",
        "category_inconsistencies",
        "statistics",
    }

    assert expected_sections.issubset(result.keys())
