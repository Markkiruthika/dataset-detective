
import json
import os
import pandas as pd

from src.analyzer import analyze_dataset
from src.report_generator import generate_reports


def test_reports_are_generated(tmp_path):
    df = pd.DataFrame({
        "Name": ["Arun", "Priya", "Kavi"],
        "Age": [21, None, 23],
        "Marks": [85, 90, 78],
    })

    result = analyze_dataset(df)

    json_path, md_path = generate_reports(df, result, str(tmp_path))

    assert os.path.isfile(json_path)
    assert os.path.isfile(md_path)


def test_json_report_is_valid(tmp_path):
    df = pd.DataFrame({
        "Name": ["Arun", "Priya"],
        "Marks": [85, 90],
    })

    result = analyze_dataset(df)
    json_path, _ = generate_reports(df, result, str(tmp_path))

    with open(json_path, "r", encoding="utf-8") as file:
        report = json.load(file)

    assert isinstance(report, dict)
    assert "profile" in report


def test_markdown_report_has_content(tmp_path):
    df = pd.DataFrame({
        "Name": ["Arun", "Priya"],
        "Marks": [85, 90],
    })

    result = analyze_dataset(df)
    _, md_path = generate_reports(df, result, str(tmp_path))

    with open(md_path, "r", encoding="utf-8") as file:
        content = file.read()

    assert len(content) > 0
    assert "Dataset" in content
