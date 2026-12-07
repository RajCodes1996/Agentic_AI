
import pandas as pd
import pytest

from io import BytesIO

from src.data.data_loader import DataLoader, DataLoadError


@pytest.fixture
def sample_dataframe():
    return pd.DataFrame({
        "Name": ["Amit", "Rahul", "Priya"],
        "Marks": [85, 90, 95],
        "Hours": [2, 3, 4]
    })


def test_load_csv(tmp_path, sample_dataframe):
    file_path = tmp_path / "students.csv"

    sample_dataframe.to_csv(file_path, index=False)

    result = DataLoader.load_dataset(file_path)

    assert result.shape == (3, 3)
    assert list(result.columns) == [
        "Name", "Marks", "Hours"
    ]


def test_load_excel(tmp_path, sample_dataframe):
    file_path = tmp_path / "students.xlsx"

    sample_dataframe.to_excel(file_path, index=False)

    result = DataLoader.load_dataset(file_path)

    assert result.shape == (3, 3)
    assert result["Marks"].mean() == 90


def test_load_uploaded_csv(sample_dataframe):
    csv_buffer = BytesIO(
        sample_dataframe.to_csv(index=False).encode("utf-8")
    )

    csv_buffer.name = "students.csv"

    result = DataLoader.load_dataset(csv_buffer)

    assert len(result) == 3


def test_unsupported_file(tmp_path):
    file_path = tmp_path / "students.txt"
    file_path.write_text("sample data")

    with pytest.raises(DataLoadError):
        DataLoader.load_dataset(file_path)


def test_missing_file(tmp_path):
    file_path = tmp_path / "missing.csv"

    with pytest.raises(DataLoadError):
        DataLoader.load_dataset(file_path)


def test_empty_dataset(tmp_path):
    file_path = tmp_path / "empty.csv"
    file_path.write_text("")

    with pytest.raises(DataLoadError):
        DataLoader.load_dataset(file_path)
