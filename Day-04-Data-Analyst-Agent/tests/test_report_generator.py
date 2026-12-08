
from pathlib import Path

import pytest

from src.reporting.report_generator import ReportGenerator


@pytest.fixture
def generator():
    return ReportGenerator()


@pytest.fixture
def sample_profile():
    return {
        "total_rows": 100,
        "total_columns": 3,
        "total_cells": 300,
        "memory_usage_mb": 0.25,
        "numerical_columns": ["Sales"],
        "categorical_columns": ["Region"],
        "datetime_columns": [],
    }


@pytest.fixture
def sample_quality():
    return {
        "quality_status": "Issues Found",
        "total_missing_values": 5,
        "duplicate_rows": 2,
        "constant_columns": [],
        "high_cardinality_columns": {},
        "missing_values": {
            "Sales": {
                "missing_count": 5,
                "missing_percentage": 5.0,
            }
        },
        "warnings": ["Missing values detected."],
    }


@pytest.fixture
def sample_eda():
    return {
        "numerical_analysis": {
            "Sales": {"mean": 250.0, "median": 220.0}
        },
        "categorical_analysis": {},
        "correlation_analysis": {},
        "insights": ["Sales has a positively skewed distribution."],
    }


@pytest.fixture
def sample_insights():
    return {
        "status": "success",
        "generated_insights": (
            "## Dataset Overview\nThe dataset contains 100 rows."
        ),
        "provider": "groq",
        "fallback_used": False,
        "observations": {},
    }


def test_build_html_returns_valid_html(
    generator, sample_profile, sample_quality, sample_eda
):
    result = generator.build_html(
        sample_profile, sample_quality, sample_eda
    )

    assert isinstance(result, str)
    assert "<!DOCTYPE html>" in result
    assert "<html lang=" in result
    assert "</html>" in result


def test_report_contains_dataset_overview(
    generator, sample_profile, sample_quality, sample_eda
):
    result = generator.build_html(
        sample_profile, sample_quality, sample_eda
    )

    assert "Dataset Overview" in result
    assert "100" in result
    assert "Sales" in result


def test_report_contains_quality_summary(
    generator, sample_profile, sample_quality, sample_eda
):
    result = generator.build_html(
        sample_profile, sample_quality, sample_eda
    )

    assert "Data Quality Summary" in result
    assert "Issues Found" in result
    assert "Missing values detected." in result


def test_report_contains_eda_results(
    generator, sample_profile, sample_quality, sample_eda
):
    result = generator.build_html(
        sample_profile, sample_quality, sample_eda
    )

    assert "Exploratory Data Analysis" in result
    assert "250.0" in result
    assert "positively skewed" in result


def test_report_contains_ai_insights(
    generator, sample_profile, sample_quality, sample_eda,
    sample_insights
):
    result = generator.build_html(
        sample_profile, sample_quality, sample_eda, sample_insights
    )

    assert "AI-Generated Insights" in result
    assert "100 rows" in result


def test_report_works_without_ai_insights(
    generator, sample_profile, sample_quality, sample_eda
):
    result = generator.build_html(
        sample_profile, sample_quality, sample_eda
    )

    assert "AI-generated insights are unavailable" in result
    assert "Dataset Overview" in result


def test_report_handles_unavailable_llm(
    generator, sample_profile, sample_quality, sample_eda
):
    insights = {
        "status": "unavailable",
        "generated_insights": None,
        "provider": None,
        "fallback_used": False,
        "observations": {
            "eda_insights": sample_eda["insights"]
        },
    }

    result = generator.build_html(
        sample_profile, sample_quality, sample_eda, insights
    )

    assert "AI-generated insights are unavailable" in result
    assert "positively skewed" in result


@pytest.mark.parametrize(
    "argument",
    ["profile", "quality", "eda"],
)
def test_invalid_input_dictionary(
    generator, sample_profile, sample_quality, sample_eda, argument
):
    inputs = {
        "profile": sample_profile,
        "quality": sample_quality,
        "eda": sample_eda,
    }
    inputs[argument] = []

    with pytest.raises(TypeError, match=argument):
        generator.build_html(
            inputs["profile"],
            inputs["quality"],
            inputs["eda"],
        )


def test_invalid_insights_type(
    generator, sample_profile, sample_quality, sample_eda
):
    with pytest.raises(TypeError, match="insights"):
        generator.build_html(
            sample_profile, sample_quality, sample_eda, []
        )


def test_html_escapes_untrusted_content(
    generator, sample_profile, sample_quality, sample_eda
):
    sample_eda["insights"] = ["<script>alert('test')</script>"]

    result = generator.build_html(
        sample_profile, sample_quality, sample_eda
    )

    assert "<script>" not in result
    assert "&lt;script&gt;" in result


def test_save_report_creates_html_file(generator, tmp_path):
    output = tmp_path / "reports" / "analysis.html"

    result = generator.save_report(
        "<html><body>Test report</body></html>",
        output,
    )

    assert result == output
    assert output.exists()
    assert output.read_text(encoding="utf-8") == (
        "<html><body>Test report</body></html>"
    )


def test_save_report_creates_parent_directories(generator, tmp_path):
    output = tmp_path / "nested" / "reports" / "analysis.html"

    generator.save_report("<html>Test</html>", output)

    assert output.exists()


def test_save_report_rejects_wrong_extension(generator, tmp_path):
    with pytest.raises(ValueError, match=".html"):
        generator.save_report("Test", tmp_path / "report.pdf")


def test_save_report_rejects_empty_content(generator, tmp_path):
    with pytest.raises(ValueError, match="non-empty"):
        generator.save_report("", tmp_path / "report.html")


def test_save_report_rejects_invalid_path(generator):
    with pytest.raises(TypeError, match="output_path"):
        generator.save_report("<html>Test</html>", 123)
