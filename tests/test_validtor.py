
import pandas as pd
import pytest

from datacraft.core.validator import validate_dataset


def test_valid_dataset():
    df = pd.DataFrame({
        "name": ["Ali", "Sara"],
        "email": ["ali@example.com", "sara@example.com"],
        "age": [25, 30]
    })

    rules = {
        "required_columns": ["name", "email", "age"],
        "columns": {
            "name": {"not_null": True, "type": "string"},
            "email": {
                "not_null": True,
                "unique": True,
                "format": "email"
            },
            "age": {
                "not_null": True,
                "type": "integer",
                "min": 0,
                "max": 120
            }
        }
    }

    report = validate_dataset(df, rules)

    assert report["is_valid"] is True
    assert report["total_issues"] == 0


def test_missing_required_column():
    df = pd.DataFrame({"name": ["Ali"]})

    rules = {
        "required_columns": ["name", "email"]
    }

    report = validate_dataset(df, rules)

    assert report["is_valid"] is False
    assert report["issues"][0]["rule"] == "required_column"


def test_missing_values():
    df = pd.DataFrame({
        "name": ["Ali", None]
    })

    rules = {
        "columns": {
            "name": {"not_null": True}
        }
    }

    report = validate_dataset(df, rules)

    assert report["issues"][0]["invalid_count"] == 1


def test_duplicate_values():
    df = pd.DataFrame({
        "email": [
            "ali@example.com",
            "ali@example.com",
            "sara@example.com"
        ]
    })

    rules = {
        "columns": {
            "email": {"unique": True}
        }
    }

    report = validate_dataset(df, rules)

    assert report["total_issues"] == 1
    assert report["issues"][0]["invalid_count"] == 2


def test_invalid_email():
    df = pd.DataFrame({
        "email": [
            "ali@example.com",
            "invalid-email"
        ]
    })

    rules = {
        "columns": {
            "email": {"format": "email"}
        }
    }

    report = validate_dataset(df, rules)

    assert report["issues"][0]["invalid_count"] == 1


def test_age_range():
    df = pd.DataFrame({
        "age": [25, -5, 150]
    })

    rules = {
        "columns": {
            "age": {
                "type": "integer",
                "min": 0,
                "max": 120
            }
        }
    }

    report = validate_dataset(df, rules)

    assert report["total_issues"] == 2


def test_invalid_input():
    with pytest.raises(TypeError):
        validate_dataset("invalid", {})


def test_unknown_rule():
    df = pd.DataFrame({"age": [25]})

    rules = {
        "columns": {
            "age": {"unknown_rule": True}
        }
    }

    with pytest.raises(ValueError):
        validate_dataset(df, rules)
