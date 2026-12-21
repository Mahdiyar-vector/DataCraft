import pandas as pd
import pytest

from datacraft.core.profiler import profile_dataset


def test_dataset_overview():
    df = pd.DataFrame({
        "name": ["Ali", "Sara", "Ali"],
        "age": [25, 28, 25]
    })

    report = profile_dataset(df)

    assert report["overview"]["total_rows"] == 3
    assert report["overview"]["total_columns"] == 2
    assert report["overview"]["duplicate_rows"] == 1


def test_missing_values():
    df = pd.DataFrame({
        "name": ["Ali", None, "Sara"],
        "age": [25, 28, 30]
    })

    report = profile_dataset(df)

    assert report["columns"]["name"]["missing_count"] == 1
    assert report["columns"]["name"]["missing_percentage"] == 33.33


def test_numeric_statistics():
    df = pd.DataFrame({
        "age": [20, 30, 40]
    })

    report = profile_dataset(df)

    stats = report["columns"]["age"]["statistics"]

    assert stats["minimum"] == 20
    assert stats["maximum"] == 40
    assert stats["mean"] == 30
    assert stats["median"] == 30


def test_empty_dataset():
    df = pd.DataFrame()

    with pytest.raises(ValueError):
        profile_dataset(df)


def test_invalid_input():
    with pytest.raises(TypeError):
        profile_dataset("not a dataframe")
