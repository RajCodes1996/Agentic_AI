
from datetime import datetime, timezone
from html import escape
from pathlib import Path


class ReportGenerator:
    """Builds and saves self-contained HTML data analysis reports."""

    def __init__(self, app_name="AI Data Analyst Agent"):
        self.app_name = app_name

    @staticmethod
    def _validate_input(data, name):
        if not isinstance(data, dict):
            raise TypeError(f"{name} must be a dictionary.")

    @staticmethod
    def _format_value(value):
        """Convert values into safe, readable HTML text."""
        return escape(str(value))

    @classmethod
    def _render_section(cls, title, data):
        if not data:
            content = "<p>No information available.</p>"
        else:
            content = (
                "<pre>"
                + cls._format_value(data)
                + "</pre>"
            )

        return f"""
        <section>
            <h2>{cls._format_value(title)}</h2>
            {content}
        </section>
        """

    @staticmethod
    def _render_insights(insights):
        if not insights:
            return "<p>AI-generated insights are unavailable.</p>"

        if isinstance(insights, dict):
            status = insights.get("status", "unknown")
            generated = insights.get("generated_insights")

            if status != "success" or not generated:
                return (
                    "<p>AI-generated insights are unavailable. "
                    "The computed analysis is included in this report.</p>"
                )

            return (
                "<pre>"
                + escape(str(generated))
                + "</pre>"
            )

        return "<pre>" + escape(str(insights)) + "</pre>"

    def build_html(self, profile, quality, eda, insights=None):
        self._validate_input(profile, "profile")
        self._validate_input(quality, "quality")
        self._validate_input(eda, "eda")

        if insights is not None and not isinstance(insights, dict):
            raise TypeError("insights must be a dictionary or None.")

        generated_at = datetime.now(timezone.utc).strftime(
            "%Y-%m-%d %H:%M:%S UTC"
        )

        overview = {
            "Total rows": profile.get("total_rows"),
            "Total columns": profile.get("total_columns"),
            "Total cells": profile.get("total_cells"),
            "Memory usage (MB)": profile.get("memory_usage_mb"),
            "Numerical columns": profile.get("numerical_columns", []),
            "Categorical columns": profile.get("categorical_columns", []),
            "Datetime columns": profile.get("datetime_columns", []),
        }

        quality_summary = {
            "Quality status": quality.get("quality_status"),
            "Total missing values": quality.get("total_missing_values"),
            "Duplicate rows": quality.get("duplicate_rows"),
            "Constant columns": quality.get("constant_columns", []),
            "High-cardinality columns": quality.get(
                "high_cardinality_columns", {}
            ),
            "Missing values by column": quality.get("missing_values", {}),
            "Warnings": quality.get("warnings", []),
        }

        eda_summary = {
            "Numerical analysis": eda.get("numerical_analysis", {}),
            "Categorical analysis": eda.get("categorical_analysis", {}),
            "Correlation analysis": eda.get("correlation_analysis", {}),
            "Computed insights": eda.get("insights", []),
        }

        ai_content = self._render_insights(insights)

        return f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Data Analysis Report</title>
    <style>
        * {{ box-sizing: border-box; }}
        body {{
            margin: 0;
            padding: 32px 16px;
            background: #f3f5f9;
            color: #202938;
            font-family: Arial, sans-serif;
            line-height: 1.6;
        }}
        main {{
            max-width: 1000px;
            margin: auto;
            padding: 36px;
            background: white;
            border-radius: 12px;
            box-shadow: 0 4px 20px rgba(0,0,0,.06);
        }}
        header {{
            padding-bottom: 20px;
            border-bottom: 2px solid #e8edf4;
            margin-bottom: 28px;
        }}
        h1 {{ margin-bottom: 5px; color: #172554; }}
        h2 {{
            margin-top: 30px;
            padding-bottom: 8px;
            color: #1d4ed8;
            border-bottom: 1px solid #e5e7eb;
        }}
        pre {{
            padding: 18px;
            overflow-x: auto;
            white-space: pre-wrap;
            overflow-wrap: anywhere;
            background: #f7f8fb;
            border: 1px solid #e5e7eb;
            border-radius: 8px;
            font-family: Consolas, monospace;
            font-size: 13px;
        }}
        .meta {{ color: #64748b; font-size: 13px; }}
        footer {{
            margin-top: 36px;
            padding-top: 16px;
            border-top: 1px solid #e5e7eb;
            color: #64748b;
            font-size: 12px;
        }}
        @media print {{
            body {{ padding: 0; background: white; }}
            main {{ box-shadow: none; padding: 16px; }}
            section {{ break-inside: avoid; }}
        }}
    </style>
</head>
<body>
<main>
    <header>
        <h1>Data Analysis Report</h1>
        <div>{self._format_value(self.app_name)}</div>
        <p class="meta">Generated: {generated_at}</p>
    </header>

    {self._render_section("Dataset Overview", overview)}
    {self._render_section("Data Quality Summary", quality_summary)}
    {self._render_section("Exploratory Data Analysis", eda_summary)}

    <section>
        <h2>AI-Generated Insights</h2>
        {ai_content}
    </section>

    <footer>
        Generated by {self._format_value(self.app_name)}.
        This report presents computed analysis results and optional
        AI-generated explanations.
    </footer>
</main>
</body>
</html>
"""

    @staticmethod
    def save_report(html_content, output_path):
        if not isinstance(html_content, str) or not html_content.strip():
            raise ValueError("html_content must be a non-empty string.")

        if not isinstance(output_path, (str, Path)):
            raise TypeError("output_path must be a string or Path.")

        path = Path(output_path)

        if path.suffix.lower() != ".html":
            raise ValueError("Report output path must use the .html extension.")

        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(html_content, encoding="utf-8")

        return path
