
import pandas as pd
import gradio as gr
import matplotlib.pyplot as plt
import seaborn as sns
import os
from pathlib import Path

from src.analyzer import analyze_dataset
from src.report_generator import generate_reports

PROJECT_ROOT = Path(__file__).resolve().parent.parent
REPORT_DIR = str(PROJECT_ROOT / "reports")
Path(REPORT_DIR).mkdir(parents=True, exist_ok=True)


def make_missing_heatmap(df):
    fig, ax = plt.subplots(figsize=(10, 4))
    missing = df.isnull()

    if not missing.any().any():
        ax.text(0.5, 0.5, "No missing values detected!",
                ha="center", va="center", fontsize=14)
        ax.axis("off")
    else:
        sns.heatmap(
            missing,
            cmap=["#2E86C1", "#E74C3C"],
            cbar=False,
            yticklabels=False,
            ax=ax
        )
        ax.set_title("Missing Values Heatmap")
        ax.set_xlabel("Dataset Columns")
        ax.set_ylabel("Dataset Rows")

    plt.tight_layout()
    return fig


def make_histograms(df):
    numeric_df = df.select_dtypes(include="number")

    if numeric_df.empty:
        fig, ax = plt.subplots()
        ax.text(0.5, 0.5, "No numeric columns available",
                ha="center", va="center")
        ax.axis("off")
        return fig

    count = len(numeric_df.columns)
    fig, axes = plt.subplots(
        count, 1,
        figsize=(9, max(4, count * 3))
    )

    if count == 1:
        axes = [axes]

    for ax, column in zip(axes, numeric_df.columns):
        sns.histplot(numeric_df[column].dropna(), kde=True, ax=ax)
        ax.set_title(f"Distribution of {column}")
        ax.set_xlabel(column)
        ax.set_ylabel("Frequency")

    plt.tight_layout()
    return fig


def make_boxplots(df):
    numeric_df = df.select_dtypes(include="number")

    if numeric_df.empty:
        fig, ax = plt.subplots()
        ax.text(0.5, 0.5, "No numeric columns available",
                ha="center", va="center")
        ax.axis("off")
        return fig

    fig, ax = plt.subplots(
        figsize=(10, max(4, len(numeric_df.columns) * 1.2))
    )

    sns.boxplot(data=numeric_df, orient="h", ax=ax)
    ax.set_title("Numeric Columns — Outlier Inspection")
    ax.set_xlabel("Values")

    plt.tight_layout()
    return fig


def analyze_file(file_path):

    empty_outputs = (
        {},
        pd.DataFrame(),
        pd.DataFrame(),
        None,
        None,
        None,
        None,
        None,
    )

    if not file_path:
        return (
            "Please upload a CSV file.",
            *empty_outputs,
            "No file uploaded."
        )

    try:
        df = pd.read_csv(file_path)

        if df.empty:
            message = (
                "## Empty Dataset\n\n"
                "Your uploaded CSV contains no data rows. "
                "Please upload a CSV file containing at least "
                "one record."
            )
            return (
                message,
                *empty_outputs,
                "Empty dataset. Please upload a CSV with data rows."
            )

        result = analyze_dataset(df)

        profile = result["profile"]
        statistics = result["statistics"]

        profile_report = f"""
# Dataset Profile

| Metric | Result |
|---|---:|
| Rows | {profile["rows"]} |
| Columns | {profile["columns"]} |
| Total cells | {profile["total_cells"]} |
| Missing cells | {profile["missing_cells"]} |
| Duplicate rows | {profile["duplicate_rows"]} |
| Memory usage | {profile["memory_usage_bytes"]:,} bytes |

### Column data types

{chr(10).join(f"- **{column}:** {dtype}" for column, dtype in profile["data_types"].items())}
"""

        findings = {
            "missing_values": result["missing_values"],
            "duplicates": result["duplicates"],
            "outliers": result["outliers"],
            "category_inconsistencies": result["category_inconsistencies"]
        }

        numeric_stats = statistics["numeric_statistics"]

        if not isinstance(numeric_stats, pd.DataFrame):
            numeric_stats = pd.DataFrame(numeric_stats)

        categorical_stats = pd.DataFrame(
            statistics["categorical_statistics"]
        )

        missing_fig = make_missing_heatmap(df)
        histogram_fig = make_histograms(df)
        boxplot_fig = make_boxplots(df)

        json_path, markdown_path = generate_reports(
            df,
            result,
            REPORT_DIR
        )

        # Create unique download paths for Gradio 6 compatibility.
        from pathlib import Path
        import shutil
        import uuid

        download_id = uuid.uuid4().hex

        download_json_path = Path(REPORT_DIR) / (
            f"dataset_report_{download_id}.json"
        )

        download_markdown_path = Path(REPORT_DIR) / (
            f"dataset_report_{download_id}.md"
        )

        shutil.copy2(json_path, download_json_path)
        shutil.copy2(markdown_path, download_markdown_path)

        json_path = str(download_json_path)
        markdown_path = str(download_markdown_path)

        status = (
            f"Analysis completed successfully! "
            f"Processed {len(df):,} rows and {len(df.columns)} columns. "
            f"Reports generated successfully."
        )

        return (
            profile_report,
            findings,
            numeric_stats,
            categorical_stats,
            missing_fig,
            histogram_fig,
            boxplot_fig,
            json_path,
            markdown_path,
            status
        )

    except pd.errors.EmptyDataError:
        message = (
            "## Invalid CSV File\n\n"
            "The uploaded file is empty or contains no readable CSV data. "
            "Please upload a valid CSV file."
        )

        return (
            message,
            *empty_outputs,
            "Invalid or empty CSV file."
        )

    except Exception:
        message = (
            "## Analysis Failed\n\n"
            "We couldn't analyze this file. Please check that it is a "
            "valid CSV file with readable data and try again."
        )

        return (
            message,
            *empty_outputs,
            "Analysis failed. Please check the CSV file and try again."
        )



def build_app():

    with gr.Blocks(
        title="Dataset Detective",
        theme=gr.themes.Soft()
    ) as demo:

        gr.Markdown("""
        # Dataset Detective
        ### Intelligent Dataset Profiling & Quality Analysis

        Upload a CSV file to automatically discover data quality issues,
        explore statistics, visualize your dataset, and download reports.
        """)

        file_input = gr.File(
            label="Upload your CSV dataset",
            file_types=[".csv"],
            type="filepath"
        )

        analyze_button = gr.Button(
            "Analyze Dataset",
            variant="primary"
        )

        status_output = gr.Markdown()

        with gr.Tab("Dataset Profile"):
            profile_output = gr.Markdown()

        with gr.Tab("Data Quality Findings"):
            findings_output = gr.JSON(label="Detected Issues")

        with gr.Tab("Numeric Statistics"):
            numeric_output = gr.Dataframe(
                label="Numeric Summary",
                interactive=False
            )

        with gr.Tab("Categorical Statistics"):
            categorical_output = gr.Dataframe(
                label="Categorical Summary",
                interactive=False
            )

            with gr.Tab("Visualizations"):

             gr.Markdown("## Dataset Visual Analysis")

            with gr.Tab("Missing Values"):
                missing_output = gr.Plot(
                    label="Missing Values Heatmap"
                )

            with gr.Tab("Distributions"):
                histogram_output = gr.Plot(
                    label="Numeric Distributions"
                )

            with gr.Tab("Outlier Inspection"):
                boxplot_output = gr.Plot(
                    label="Numeric Boxplots"
                )

        with gr.Tab("Download Reports"):

            gr.Markdown("""
            ## Download Your Analysis Reports

            Your reports contain the dataset profile, data quality
            findings, and statistical summaries.
            """)

            json_output = gr.DownloadButton(
                label="Download JSON Report"
            )

            markdown_output = gr.DownloadButton(
                label="Download Markdown Report"
            )
        analyze_button.click(
            fn=analyze_file,
            inputs=file_input,
            outputs=[
                profile_output,
                findings_output,
                numeric_output,
                categorical_output,
                missing_output,
                histogram_output,
                boxplot_output,
                json_output,
                markdown_output,
                status_output
            ]
        )

    return demo


if __name__ == "__main__":
    demo = build_app()
    demo.launch(
        server_name="127.0.0.1",
        server_port=7860,
        share=False
    )
