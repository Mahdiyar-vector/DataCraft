import pandas as pd
import pytest
from datacraft.core.loader import (load_dataset, DataLoadError)


def test_load_valid_csv(tmp_path):
    # Arrange
    file_path = tmp_path / "customers.csv"

    file_path.write_text(
        "name,age\nAli,25\nSara,28\n",
        encoding="utf-8"
    )

    # Act
    df = load_dataset(file_path)

    # Assert
    assert len(df) == 2
    assert list(df.columns) == ["name", "age"]


def test_file_not_found():
    with pytest.raises(FileNotFoundError):
        load_dataset("nonexistent.csv")


def test_unsupported_format(tmp_path):
    file_path = tmp_path / "data.txt"
    file_path.write_text("sample data")

    with pytest.raises(DataLoadError):
        load_dataset(file_path)


def test_load_empty_csv(tmp_path):
    file_path = tmp_path / "empty.csv"
    file_path.write_text("", encoding="utf-8")

    with pytest.raises(DataLoadError):
        load_dataset(file_path)
