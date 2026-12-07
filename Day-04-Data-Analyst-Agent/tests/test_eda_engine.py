
import pandas as pd
import pytest

from src.analysis.eda_engine import EDAEngine


@pytest.fixture
def sample_dataframe():
    return pd.DataFrame({
        "Study_Hours": [1, 2, 3, 4, 5],
        "Marks": [20, 40, 60, 80, 100],
        "Department": ["CS", "IT", "CS", "IT", "CS"]
    })


def test_dataset_dimensions(sample_dataframe):
    result = EDAEngine.analyze(sample_dataframe)

    assert result["total_rows"] == 5
    assert result["total_columns"] == 3


def test_numerical_columns(sample_dataframe):
    result = EDAEngine.analyze(sample_dataframe)

    assert "Study_Hours" in result["numerical_columns"]
    assert "Marks" in result["numerical_columns"]


def test_categorical_columns(sample_dataframe):
    result = EDAEngine.analyze(sample_dataframe)

    assert "Department" in result["categorical_columns"]


def test_numerical_statistics(sample_dataframe):
    result = EDAEngine.analyze(sample_dataframe)

    statistics = result["numerical_analysis"]["Marks"]

    assert statistics["mean"] == 60.0
    assert statistics["median"] == 60.0
    assert statistics["minimum"] == 20.0
    assert statistics["maximum"] == 100.0


def test_categorical_statistics(sample_dataframe):
    result = EDAEngine.analyze(sample_dataframe)

    statistics = result["categorical_analysis"]["Department"]

    assert statistics["unique_values"] == 2
    assert statistics["most_frequent"] == "CS"


def test_correlation_analysis(sample_dataframe):
    result = EDAEngine.analyze(sample_dataframe)

    correlation = result["correlation_analysis"]

    assert correlation["Study_Hours"]["Marks"] == pytest.approx(1.0)


def test_strong_correlation_insight(sample_dataframe):
    result = EDAEngine.analyze(sample_dataframe)

    assert any(
        "strong positive correlation" in insight
        for insight in result["insights"]
    )


def test_missing_values_handling():
    dataframe = pd.DataFrame({
        "Marks": [70, None, 90],
        "Hours": [2, 3, 4]
    })

    result = EDAEngine.analyze(dataframe)

    assert result["numerical_analysis"]["Marks"]["mean"] == 80.0


def test_single_numerical_column():
    dataframe = pd.DataFrame({
        "Marks": [70, 80, 90]
    })

    result = EDAEngine.analyze(dataframe)

    assert result["correlation_analysis"] == {}


def test_empty_dataframe():
    with pytest.raises(ValueError):
        EDAEngine.analyze(pd.DataFrame())


def test_invalid_input():
    with pytest.raises(TypeError):
        EDAEngine.analyze("invalid data")
