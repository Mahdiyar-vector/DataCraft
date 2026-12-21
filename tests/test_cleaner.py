
import pandas as pd

from datacraft.core.cleaner import remove_duplicates, trim_whitespace, handle_missing_values, clean_dataset


def test_remove_duplicates():
    df = pd.DataFrame({
        "name": ["Ali", "Sara", "Ali"],
        "age": [25, 30, 25]
    })

    cleaned_df, report = remove_duplicates(df)

    assert len(cleaned_df) == 2
    assert report["removed_rows"] == 1
    assert report["rows_before"] == 3
    assert report["rows_after"] == 2


def test_original_dataframe_is_unchanged():
    df = pd.DataFrame({
        "name": ["Ali", "Sara", "Ali"],
        "age": [25, 30, 25]
    })

    original_df = df.copy()

    remove_duplicates(df)

    pd.testing.assert_frame_equal(df, original_df)


def test_invalid_input():
    import pytest

    with pytest.raises(TypeError):
        remove_duplicates("invalid")


def test_trim_whitespace():
    df = pd.DataFrame({
        "name": [" Ali ", "Sara", " Reza"],
        "age": [25, 30, 28]
    })

    cleaned_df, report = trim_whitespace(df)

    assert cleaned_df["name"].tolist() == [
        "Ali", "Sara", "Reza"
    ]

    assert report["modified_values"] == 2


def test_trim_preserves_original_dataframe():
    df = pd.DataFrame({
        "name": [" Ali ", "Sara"]
    })

    original_df = df.copy()

    trim_whitespace(df)

    pd.testing.assert_frame_equal(df, original_df)


def test_trim_invalid_input():
    import pytest

    with pytest.raises(TypeError):
        trim_whitespace("invalid")


def test_missing_values_report():
    df = pd.DataFrame({
        "name": ["Ali", "Sara", None],
        "age": [25, None, 30]
    })

    cleaned_df, report = handle_missing_values(df)

    assert report["missing_before"] == 2
    assert report["missing_after"] == 2
    assert len(cleaned_df) == 3


def test_missing_values_drop():
    df = pd.DataFrame({
        "name": ["Ali", "Sara", None],
        "age": [25, None, 30]
    })

    cleaned_df, report = handle_missing_values(
        df,
        strategy="drop"
    )

    assert len(cleaned_df) == 1
    assert report["rows_before"] == 3
    assert report["rows_after"] == 1


def test_missing_values_fill():
    df = pd.DataFrame({
        "name": ["Ali", "Sara", None]
    })

    cleaned_df, report = handle_missing_values(
        df,
        strategy="fill",
        fill_value="Unknown"
    )

    assert cleaned_df["name"].iloc[2] == "Unknown"
    assert report["missing_after"] == 0


def test_missing_values_numeric_fill():
    df = pd.DataFrame({
        "age": [25, None, 30]
    })

    cleaned_df, report = handle_missing_values(
        df,
        strategy="fill",
        fill_value=0
    )

    assert cleaned_df["age"].iloc[1] == 0
    assert report["missing_after"] == 0


def test_missing_values_reject_incompatible_fill():
    import pytest

    df = pd.DataFrame({
        "age": [25, None, 30]
    })

    with pytest.raises(TypeError):
        handle_missing_values(
            df,
            strategy="fill",
            fill_value="Unknown"
        )


def test_missing_values_invalid_strategy():
    import pytest

    df = pd.DataFrame({"name": ["Ali"]})

    with pytest.raises(ValueError):
        handle_missing_values(df, strategy="invalid")


def test_missing_values_fill_without_value():
    import pytest

    df = pd.DataFrame({"name": ["Ali", None]})

    with pytest.raises(ValueError):
        handle_missing_values(df, strategy="fill")


def test_missing_values_mean():
    df = pd.DataFrame({
        "age": [20, 30, None, 40]
    })

    cleaned_df, report = handle_missing_values(
        df,
        strategy="fill",
        fill_method="mean"
    )

    assert cleaned_df["age"].iloc[2] == 30
    assert cleaned_df["age"].isna().sum() == 0


def test_missing_values_median():
    df = pd.DataFrame({
        "age": [20, 30, None, 40, 200]
    })

    cleaned_df, report = handle_missing_values(
        df,
        strategy="fill",
        fill_method="median"
    )

    assert cleaned_df["age"].iloc[2] == 35
    assert cleaned_df["age"].isna().sum() == 0


def test_missing_values_mode():
    df = pd.DataFrame({
        "city": [
            "Tehran",
            "Shiraz",
            "Tehran",
            None
        ]
    })

    cleaned_df, report = handle_missing_values(
        df,
        strategy="fill",
        fill_method="mode"
    )

    assert cleaned_df["city"].iloc[3] == "Tehran"
    assert cleaned_df["city"].isna().sum() == 0


def test_mean_rejects_string_column():
    import pytest

    df = pd.DataFrame({
        "city": ["Tehran", None, "Shiraz"]
    })

    with pytest.raises(TypeError):
        handle_missing_values(
            df,
            strategy="fill",
            fill_method="mean"
        )


def test_invalid_fill_method():
    import pytest

    df = pd.DataFrame({
        "age": [20, None, 30]
    })

    with pytest.raises(ValueError):
        handle_missing_values(
            df,
            strategy="fill",
            fill_method="unknown"
        )


def test_clean_dataset_pipeline():
    df = pd.DataFrame({
        "name": [" Ali ", "Sara", "Ali", " Reza "],
        "age": [25, 30, 25, None]
    })

    cleaned_df, report = clean_dataset(
        df,
        trim_strings=True,
        remove_duplicate_rows=True,
        missing_strategy="drop"
    )

    assert len(cleaned_df) == 2
    assert cleaned_df["name"].tolist() == ["Ali", "Sara"]
    assert cleaned_df.isna().sum().sum() == 0

    assert report["rows_before"] == 4
    assert report["rows_after"] == 2
    assert report["missing_before"] == 1
    assert report["missing_after"] == 0


def test_clean_dataset_preserves_original():
    df = pd.DataFrame({
        "name": [" Ali ", "Sara", "Ali"],
        "age": [25, 30, 25]
    })

    original_df = df.copy(deep=True)

    clean_dataset(df)

    pd.testing.assert_frame_equal(df, original_df)


def test_clean_dataset_without_optional_steps():
    df = pd.DataFrame({
        "name": [" Ali ", "Sara", "Ali"],
        "age": [25, 30, 25]
    })

    cleaned_df, report = clean_dataset(
        df,
        trim_strings=False,
        remove_duplicate_rows=False
    )

    assert len(cleaned_df) == 3
    assert cleaned_df["name"].iloc[0] == " Ali "
    assert len(report["steps"]) == 1


def test_clean_dataset_with_mean():
    df = pd.DataFrame({
        "age": [20, 30, None, 40]
    })

    cleaned_df, report = clean_dataset(
        df,
        missing_strategy="fill",
        fill_method="mean"
    )

    assert cleaned_df["age"].iloc[2] == 30
    assert cleaned_df["age"].isna().sum() == 0
