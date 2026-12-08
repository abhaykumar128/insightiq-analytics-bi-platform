"""Data Profiling Module

Analyzes column distributions, identifies null patterns, computes cardinalities,
inspects memory usage, and generates dataset statistical profiles.
"""

from typing import Any, Dict, List, Optional
import numpy as np
import pandas as pd

from etl.monitoring.tracker import PipelineTracker


class DataProfiler:
    """Computes exploratory data profiling metrics across tabular datasets."""

    def __init__(self, tracker: Optional[PipelineTracker] = None):
        self.tracker = tracker

    def profile_dataframe(self, df: pd.DataFrame, dataset_name: str = "dataset") -> Dict[str, Any]:
        """Profiles a DataFrame and returns structured column-level metrics."""
        total_rows = len(df)
        total_cols = len(df.columns)
        memory_usage_mb = round(df.memory_usage(deep=True).sum() / (1024 * 1024), 2)

        column_profiles: Dict[str, Dict[str, Any]] = {}

        for col in df.columns:
            series = df[col]
            # Detect nulls (both explicit NaN/None and empty string representations)
            if series.dtype == "object" or pd.api.types.is_string_dtype(series):
                empty_strings = (series == "").sum()
                null_count = int(series.isna().sum() + empty_strings)
            else:
                null_count = int(series.isna().sum())

            null_pct = round((null_count / total_rows * 100), 2) if total_rows > 0 else 0.0
            distinct_count = int(series.nunique(dropna=True))
            uniqueness_pct = round((distinct_count / total_rows * 100), 2) if total_rows > 0 else 0.0

            col_profile: Dict[str, Any] = {
                "inferred_type": str(series.dtype),
                "null_count": null_count,
                "null_percentage": null_pct,
                "distinct_count": distinct_count,
                "uniqueness_percentage": uniqueness_pct,
                "sample_values": series.dropna().head(3).tolist(),
            }

            # If numeric, include basic statistical distribution
            if pd.api.types.is_numeric_dtype(series):
                valid_num = pd.to_numeric(series, errors="coerce").dropna()
                if len(valid_num) > 0:
                    col_profile["min"] = float(valid_num.min())
                    col_profile["max"] = float(valid_num.max())
                    col_profile["mean"] = round(float(valid_num.mean()), 2)
                    col_profile["median"] = round(float(valid_num.median()), 2)

            column_profiles[col] = col_profile

        profile_summary = {
            "dataset_name": dataset_name,
            "total_rows": total_rows,
            "total_columns": total_cols,
            "memory_usage_mb": memory_usage_mb,
            "columns": column_profiles,
        }

        if self.tracker:
            self.tracker.log(
                "INFO",
                "Profiler",
                f"Profiled '{dataset_name}': {total_rows:,} rows, {total_cols} cols, {memory_usage_mb} MB",
            )

        return profile_summary

    def generate_markdown_report(self, profile: Dict[str, Any]) -> str:
        """Converts profile dictionary into a human-readable Markdown summary table."""
        lines = [
            f"# Data Profile Report: {profile['dataset_name']}",
            f"- **Total Records**: {profile['total_rows']:,}",
            f"- **Total Columns**: {profile['total_columns']}",
            f"- **Memory Usage**: {profile['memory_usage_mb']} MB",
            "",
            "| Column Name | Inferred Type | Null Count | Null % | Distinct Values | Uniqueness % | Sample Values |",
            "| :--- | :--- | :--- | :--- | :--- | :--- | :--- |",
        ]

        for col, stats in profile["columns"].items():
            samples = ", ".join(str(s) for s in stats["sample_values"][:2])
            lines.append(
                f"| `{col}` | `{stats['inferred_type']}` | {stats['null_count']:,} | {stats['null_percentage']}% | "
                f"{stats['distinct_count']:,} | {stats['uniqueness_percentage']}% | {samples} |"
            )

        return "\n".join(lines)
