
# Dataset Detective 🔍

**An interactive dataset profiling and data quality analysis tool built with Python, Pandas, and Gradio.**

Dataset Detective helps users understand their CSV datasets by automatically generating dataset profiles, identifying common data quality issues, calculating statistical summaries, creating visualizations, and exporting analysis reports.

## Features

- **Dataset Profiling:** View dataset dimensions, column information, and data types.
- **Missing Value Detection:** Identify missing values and their distribution.
- **Duplicate Detection:** Find duplicate records.
- **Outlier Detection:** Identify potential numerical outliers using statistical analysis.
- **Category Inconsistency Detection:** Find inconsistent categorical values.
- **Statistical Analysis:** Generate numerical and categorical summaries.
- **Visualizations:** Explore missing-value heatmaps, histograms, and boxplots.
- **Report Generation:** Export analysis results as JSON and Markdown reports.
- **Interactive Interface:** Upload and analyze CSV files through a Gradio interface.

## Technology Stack

- Python
- Pandas
- NumPy
- Matplotlib
- Seaborn
- Gradio
- Pytest

## Project Structure

```text
Dataset_Detective_v2/
├── src/
│   ├── analyzer.py
│   ├── app.py
│   └── report_generator.py
├── datasets/
│   ├── raw/
│   └── test/
│       └── sample_dataset.csv
├── reports/
│   ├── dataset_report.json
│   └── dataset_report.md
├── visualizations/
├── tests/
│   ├── test_analyzer.py
│   └── test_report_generator.py
├── README.md
└── requirements.txt
```

## Installation

Clone the repository:

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd Dataset_Detective_v2
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Run the Application

```bash
python -m src.app
```

The application provides an interactive interface for uploading CSV datasets and exploring analysis results.

## Run Automated Tests

```bash
python -m pytest tests/ -v
```

## Test Results

**9 automated tests passed.**

The test suite covers dataset profiling, missing values, duplicate detection, outlier detection, statistical profiling, complete analysis, and report generation.

## Privacy

Dataset analysis is performed locally by the application. No external AI API is required for the implemented analysis workflow.

Avoid exposing sensitive datasets through public hosting or shared application links.

## Project Status

Current version: MVP

Future improvements may include:
- More advanced data quality rules
- Additional visualization options
- Customizable report exports
- Larger dataset handling and performance improvements

---

**Dataset Detective — Discover your data before you use it.**
