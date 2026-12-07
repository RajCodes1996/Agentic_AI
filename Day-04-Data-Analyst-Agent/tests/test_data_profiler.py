
import pandas as pd
import pytest

from src.data.data_profiler import DataProfiler

@pytest.fixture
def sample_dataframe():
    return pd.DataFrame({
        "Name": ["Amit", "Rahul", "Priya", "Neha"],
        "Study_Hours": [2, 4, 5, 3],
        "Marks": [65, 85, 95, 75],
        "Subject": ["Maths", "Science", "Maths", "English"]
    })

def test_dataset_dimensions(sample_dataframe):
    profile = DataProfiler.profile(sample_dataframe)

    assert profile["total_rows"] == 4
    assert profile["total_columns"] == 4
    assert profile["total_cells"] == 16

def test_numerical_columns(sample_dataframe):
    profile = DataProfiler.profile(sample_dataframe)

    assert profile["numerical_columns"] == [
        "Study_Hours", "Marks"
    ]

def test_categorical_columns(sample_dataframe):
    profile = DataProfiler.profile(sample_dataframe)

    assert profile["categorical_columns"] == [
        "Name", "Subject"
    ]

def test_numerical_statistics(sample_dataframe):
    profile = DataProfiler.profile(sample_dataframe)

    marks = profile["numerical_summary"]["Marks"]

    assert marks["mean"] == 80.0
    assert marks["median"] == 80.0
    assert marks["min"] == 65.0
    assert marks["max"] == 95.0

def test_categorical_statistics(sample_dataframe):
    profile = DataProfiler.profile(sample_dataframe)

    subject = profile["categorical_summary"]["Subject"]

    assert subject["unique_values"] == 3
    assert subject["most_frequent"] == "Maths"

def test_column_data_types(sample_dataframe):
    profile = DataProfiler.profile(sample_dataframe)

    assert profile["column_types"]["Marks"] == "int64"
    assert profile["column_types"]["Name"] in {"object", "str"}

def test_memory_usage(sample_dataframe):
    profile = DataProfiler.profile(sample_dataframe)

    assert profile["memory_usage_mb"] > 0

def test_empty_dataframe():
    dataframe = pd.DataFrame()

    with pytest.raises(ValueError):
        DataProfiler.profile(dataframe)

def test_invalid_input():
    with pytest.raises(TypeError):
        DataProfiler.profile(["Amit", "Rahul"])

def test_missing_values_in_numerical_column():
    dataframe = pd.DataFrame({
        "Marks": [80, None, 90]
    })

    profile = DataProfiler.profile(dataframe)

    marks = profile["numerical_summary"]["Marks"]

    assert marks["count"] == 2
    assert marks["mean"] == 85.0