
from unittest.mock import MagicMock

import pytest

from src.llm.insight_generator import InsightGenerator
from src.llm.llm_client import LLMUnavailableError


@pytest.fixture
def sample_profile():
    return {
        "total_rows": 100,
        "total_columns": 3,
        "total_cells": 300,
        "numerical_columns": ["Sales"],
        "categorical_columns": ["Region"],
        "numerical_summary": {
            "Sales": {
                "count": 100,
                "mean": 250.0,
                "median": 220.0,
                "std": 50.0,
                "min": 100.0,
                "max": 500.0,
                "unique_values": 80,
            }
        },
        "categorical_summary": {
            "Region": {
                "count": 100,
                "unique_values": 3,
                "most_frequent": "North",
                "top_values": {
                    "North": 50,
                    "South": 30,
                    "East": 20,
                },
            }
        },
    }


@pytest.fixture
def sample_quality():
    return {
        "total_rows": 100,
        "total_columns": 3,
        "missing_values": {
            "Sales": {
                "missing_count": 5,
                "missing_percentage": 5.0,
            }
        },
        "total_missing_values": 5,
        "duplicate_rows": 2,
        "constant_columns": [],
        "high_cardinality_columns": {},
        "warnings": [
            "Missing values detected.",
            "2 duplicate rows detected.",
        ],
        "quality_status": "Issues Found",
    }


@pytest.fixture
def sample_eda():
    return {
        "total_rows": 100,
        "total_columns": 3,
        "numerical_columns": ["Sales"],
        "categorical_columns": ["Region"],
        "numerical_analysis": {
            "Sales": {
                "mean": 250.0,
                "median": 220.0,
                "standard_deviation": 50.0,
                "minimum": 100.0,
                "maximum": 500.0,
                "skewness": 1.2,
                "unique_values": 80,
            }
        },
        "categorical_analysis": {},
        "correlation_analysis": {},
        "insights": [
            "Sales has a positively skewed distribution."
        ],
    }


@pytest.fixture
def mock_llm():
    return MagicMock()


@pytest.fixture
def generator(mock_llm):
    return InsightGenerator(llm_client=mock_llm)


# ==========================================
# SUCCESS TESTS
# ==========================================

def test_generate_insights_success(
    generator,
    mock_llm,
    sample_profile,
    sample_quality,
    sample_eda,
):
    mock_llm.generate.return_value = (
        "## Dataset Overview\n"
        "The dataset contains 100 rows."
    )
    mock_llm.last_provider = "groq"
    mock_llm.provider = "groq"

    result = generator.generate(
        sample_profile,
        sample_quality,
        sample_eda,
    )

    assert result["status"] == "success"
    assert "100 rows" in result["generated_insights"]
    assert result["provider"] == "groq"
    assert result["fallback_used"] is False


def test_generate_uses_llm_client(
    generator,
    mock_llm,
    sample_profile,
    sample_quality,
    sample_eda,
):
    mock_llm.generate.return_value = "Analysis complete."
    mock_llm.last_provider = "groq"
    mock_llm.provider = "groq"

    generator.generate(
        sample_profile,
        sample_quality,
        sample_eda,
    )

    mock_llm.generate.assert_called_once()

    kwargs = mock_llm.generate.call_args.kwargs

    assert kwargs["temperature"] == 0.2
    assert kwargs["max_tokens"] == 1500
    assert kwargs["system_prompt"]


def test_fallback_provider_is_reported(
    generator,
    mock_llm,
    sample_profile,
    sample_quality,
    sample_eda,
):
    mock_llm.generate.return_value = "Fallback analysis."
    mock_llm.last_provider = "ollama"
    mock_llm.provider = "groq"

    result = generator.generate(
        sample_profile,
        sample_quality,
        sample_eda,
    )

    assert result["status"] == "success"
    assert result["provider"] == "ollama"
    assert result["fallback_used"] is True


# ==========================================
# FAILURE HANDLING
# ==========================================

def test_llm_unavailable_returns_computed_observations(
    generator,
    mock_llm,
    sample_profile,
    sample_quality,
    sample_eda,
):
    mock_llm.generate.side_effect = LLMUnavailableError(
        "Providers unavailable."
    )

    result = generator.generate(
        sample_profile,
        sample_quality,
        sample_eda,
    )

    assert result["status"] == "unavailable"
    assert result["generated_insights"] is None
    assert result["provider"] is None

    assert result["observations"]["eda_insights"] == (
        sample_eda["insights"]
    )

    assert result["observations"]["quality_warnings"] == (
        sample_quality["warnings"]
    )


def test_quality_findings_are_preserved(
    generator,
    mock_llm,
    sample_profile,
    sample_quality,
    sample_eda,
):
    mock_llm.generate.side_effect = LLMUnavailableError()

    result = generator.generate(
        sample_profile,
        sample_quality,
        sample_eda,
    )

    assert result["observations"]["quality_status"] == "Issues Found"


# ==========================================
# INPUT VALIDATION
# ==========================================

@pytest.mark.parametrize(
    "argument,name",
    [
        ("profile", "profile"),
        ("quality", "quality"),
        ("eda", "eda"),
    ],
)
def test_invalid_input_dictionary(
    generator,
    sample_profile,
    sample_quality,
    sample_eda,
    argument,
    name,
):
    inputs = {
        "profile": sample_profile,
        "quality": sample_quality,
        "eda": sample_eda,
    }

    inputs[argument] = []

    with pytest.raises(TypeError, match=name):
        generator.generate(
            inputs["profile"],
            inputs["quality"],
            inputs["eda"],
        )


# ==========================================
# PAYLOAD AND EVIDENCE TESTS
# ==========================================

def test_prompt_contains_computed_results(
    generator,
    mock_llm,
    sample_profile,
    sample_quality,
    sample_eda,
):
    mock_llm.generate.return_value = "Analysis complete."
    mock_llm.last_provider = "groq"
    mock_llm.provider = "groq"

    generator.generate(
        sample_profile,
        sample_quality,
        sample_eda,
    )

    prompt = mock_llm.generate.call_args.kwargs["prompt"]

    assert '"total_rows": 100' in prompt
    assert '"duplicate_rows": 2' in prompt
    assert '"mean": 250.0' in prompt


def test_prompt_does_not_include_raw_dataset_rows(
    generator,
    mock_llm,
    sample_profile,
    sample_quality,
    sample_eda,
):
    mock_llm.generate.return_value = "Analysis complete."
    mock_llm.last_provider = "groq"
    mock_llm.provider = "groq"

    generator.generate(
        sample_profile,
        sample_quality,
        sample_eda,
    )

    prompt = mock_llm.generate.call_args.kwargs["prompt"]

    assert "raw_dataset_rows" not in prompt
    assert "DataFrame" not in prompt


def test_deterministic_observations_are_not_lost(
    generator,
    mock_llm,
    sample_profile,
    sample_quality,
    sample_eda,
):
    mock_llm.generate.side_effect = LLMUnavailableError()

    result = generator.generate(
        sample_profile,
        sample_quality,
        sample_eda,
    )

    assert (
        "Sales has a positively skewed distribution."
        in result["observations"]["eda_insights"]
    )

    assert len(result["observations"]["quality_warnings"]) == 2


def test_invalid_json_numeric_values_are_rejected(
    generator,
    sample_profile,
    sample_quality,
    sample_eda,
):
    sample_profile["invalid_number"] = float("nan")

    with pytest.raises(ValueError):
        generator.generate(
            sample_profile,
            sample_quality,
            sample_eda,
        )


def test_generator_does_not_modify_input(
    generator,
    mock_llm,
    sample_profile,
    sample_quality,
    sample_eda,
):
    mock_llm.generate.side_effect = LLMUnavailableError()

    original_rows = sample_profile["total_rows"]
    original_warnings = list(sample_quality["warnings"])
    original_insights = list(sample_eda["insights"])

    generator.generate(
        sample_profile,
        sample_quality,
        sample_eda,
    )

    assert sample_profile["total_rows"] == original_rows
    assert sample_quality["warnings"] == original_warnings
    assert sample_eda["insights"] == original_insights
