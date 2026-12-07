
import pandas as pd
import pytest

from src.data.data_quality import DataQualityAnalyzer


@pytest.fixture
def sample_dataframe():
    return pd.DataFrame({
        "Name": ["Amit", "Rahul", "Priya", "Amit"],
        "Marks": [85, None, 95, 85],
        "City": ["Delhi", "Mumbai", "Delhi", "Delhi"],
        "Constant": [1, 1, 1, 1]
    })


def test_missing_values_detection(sample_dataframe):
    result = DataQualityAnalyzer.analyze(sample_dataframe)

    assert result["total_missing_values"] == 1
    assert "Marks" in result["missing_values"]
    assert result["missing_values"]["Marks"]["missing_percentage"] == 25.0


def test_duplicate_rows_detection(sample_dataframe):
    result = DataQualityAnalyzer.analyze(sample_dataframe)

    assert result["duplicate_rows"] == 1


def test_constant_columns_detection(sample_dataframe):
    result = DataQualityAnalyzer.analyze(sample_dataframe)

    assert "Constant" in result["constant_columns"]


def test_high_cardinality_detection():
    dataframe = pd.DataFrame({
        "Student_ID": [101, 102, 103, 104, 105],
        "Department": ["CS", "IT", "CS", "IT", "CS"]
    })

    result = DataQualityAnalyzer.analyze(
        dataframe,
        high_cardinality_threshold=0.8
    )

    assert "Student_ID" in result["high_cardinality_columns"]
    assert "Department" not in result["high_cardinality_columns"]


def test_quality_warnings(sample_dataframe):
    result = DataQualityAnalyzer.analyze(sample_dataframe)

    assert result["quality_status"] == "Issues Found"
    assert len(result["warnings"]) > 0


def test_good_quality_dataset():
    dataframe = pd.DataFrame({
        "Name": ["Amit", "Rahul", "Priya"],
        "Marks": [85, 75, 95]
    })

    result = DataQualityAnalyzer.analyze(dataframe)

    assert result["quality_status"] == "Good"
    assert result["duplicate_rows"] == 0
    assert result["total_missing_values"] == 0


def test_empty_dataframe():
    with pytest.raises(ValueError):
        DataQualityAnalyzer.analyze(pd.DataFrame())


def test_invalid_input():
    with pytest.raises(TypeError):
        DataQualityAnalyzer.analyze("invalid data")


def test_invalid_threshold():
    dataframe = pd.DataFrame({"Marks": [70, 80, 90]})

    with pytest.raises(ValueError):
        DataQualityAnalyzer.analyze(
            dataframe,
            high_cardinality_threshold=0
        )