
from io import BytesIO

import pytest

from src.data.data_validator import (
    DataValidator,
    DataValidationError
)


def test_valid_csv_file(tmp_path):
    file_path = tmp_path / "students.csv"
    file_path.write_text("Name,Marks\nAmit,85")

    assert DataValidator.validate_file(file_path) is True


def test_valid_uploaded_csv():
    uploaded_file = BytesIO(b"Name,Marks\nAmit,85")
    uploaded_file.name = "students.csv"

    assert DataValidator.validate_file(uploaded_file) is True


def test_unsupported_extension(tmp_path):
    file_path = tmp_path / "students.txt"
    file_path.write_text("sample data")

    with pytest.raises(DataValidationError):
        DataValidator.validate_file(file_path)


def test_missing_file(tmp_path):
    file_path = tmp_path / "missing.csv"

    with pytest.raises(DataValidationError):
        DataValidator.validate_file(file_path)


def test_empty_file(tmp_path):
    file_path = tmp_path / "empty.csv"
    file_path.touch()

    with pytest.raises(DataValidationError):
        DataValidator.validate_file(file_path)


def test_file_size_limit(tmp_path):
    file_path = tmp_path / "large.csv"

    file_path.write_bytes(b"A" * 1024)

    with pytest.raises(DataValidationError):
        DataValidator.validate_file(
            file_path,
            max_size_mb=0.0001
        )


def test_uploaded_file_pointer_reset():
    uploaded_file = BytesIO(b"Name,Marks\nAmit,85")
    uploaded_file.name = "students.csv"

    uploaded_file.seek(5)

    assert DataValidator.validate_file(uploaded_file) is True
    assert uploaded_file.tell() == 0


def test_invalid_size_configuration(tmp_path):
    file_path = tmp_path / "students.csv"
    file_path.write_text("Name,Marks\nAmit,85")

    with pytest.raises(ValueError):
        DataValidator.validate_file(
            file_path,
            max_size_mb=0
        )
