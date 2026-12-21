
import pandas as pd
import pytest

from datacraft.core.exporter import (
    save_dataset,
    DataExportError
)


def test_save_csv(tmp_path):
    df = pd.DataFrame({
        "name": ["Ali", "Sara"],
        "age": [25, 30]
    })

    output_path = tmp_path / "customers.csv"

    report = save_dataset(df, output_path)

    assert output_path.exists()
    assert report["format"] == "csv"
    assert report["rows_saved"] == 2

    loaded_df = pd.read_csv(output_path)

    pd.testing.assert_frame_equal(loaded_df, df)


def test_save_excel(tmp_path):
    df = pd.DataFrame({
        "name": ["Ali", "Sara"],
        "age": [25, 30]
    })

    output_path = tmp_path / "customers.xlsx"

    report = save_dataset(df, output_path)

    assert output_path.exists()
    assert report["format"] == "xlsx"
    assert report["columns_saved"] == 2

    loaded_df = pd.read_excel(output_path)

    pd.testing.assert_frame_equal(loaded_df, df)


def test_unsupported_export_format(tmp_path):
    df = pd.DataFrame({
        "name": ["Ali", "Sara"]
    })

    output_path = tmp_path / "customers.json"

    with pytest.raises(ValueError):
        save_dataset(df, output_path)


def test_export_invalid_input(tmp_path):
    with pytest.raises(TypeError):
        save_dataset(
            ["Ali", "Sara"],
            tmp_path / "customers.csv"
        )


def test_export_creates_parent_directory(tmp_path):
    df = pd.DataFrame({
        "name": ["Ali", "Sara"]
    })

    output_path = (
        tmp_path / "new_folder" / "customers.csv"
    )

    save_dataset(df, output_path)

    assert output_path.exists()
    assert output_path.parent.exists()
