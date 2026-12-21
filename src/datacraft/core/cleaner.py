from numbers import Number
import pandas as pd


def remove_duplicates(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:

    if not isinstance(df, pd.DataFrame):
        raise TypeError("Input must be a pandas DataFrame.")

    # Create a copy to preserve the original dataset
    cleaned_df = df.copy()

    # Count duplicate rows before removal
    duplicates_count = int(
        cleaned_df.duplicated().sum()
    )

    # Remove duplicate rows
    cleaned_df = cleaned_df.drop_duplicates(
        keep="first"
    ).reset_index(drop=True)

    # Create cleaning report
    report = {
        "operation": "remove_duplicates",
        "rows_before": len(df),
        "rows_after": len(cleaned_df),
        "removed_rows": duplicates_count,
    }

    return cleaned_df, report


def trim_whitespace(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:

    if not isinstance(df, pd.DataFrame):
        raise TypeError("Input must be a pandas DataFrame.")

    cleaned_df = df.copy()

    modified_values = 0

    for column in cleaned_df.select_dtypes(
        include=["object", "string"]
    ).columns:

        original_values = cleaned_df[column]

        cleaned_values = original_values.str.strip()

        modified_values += int(
            (
                original_values.notna()
                & (original_values != cleaned_values)
            ).sum()
        )

        cleaned_df[column] = cleaned_values

    report = {
        "operation": "trim_whitespace",
        "modified_values": modified_values,
        "columns_processed": len(
            cleaned_df.select_dtypes(
                include=["object", "string"]
            ).columns
        ),
    }

    return cleaned_df, report


def handle_missing_values(
    df: pd.DataFrame,
    strategy: str = "report",
    fill_value=None,
    fill_method: str = "constant"
) -> tuple[pd.DataFrame, dict]:

    if not isinstance(df, pd.DataFrame):
        raise TypeError("Input must be a pandas DataFrame.")

    if strategy not in {"report", "drop", "fill"}:
        raise ValueError(
            f"Unsupported strategy: {strategy}"
        )

    cleaned_df = df.copy()

    missing_before = int(
        cleaned_df.isna().sum().sum()
    )

    if strategy == "report":
        pass

    elif strategy == "drop":
        cleaned_df = (
            cleaned_df.dropna()
            .reset_index(drop=True)
        )

    elif strategy == "fill":

        if fill_method not in {
            "constant", "mean", "median", "mode"
        }:
            raise ValueError(
                f"Unsupported fill method: {fill_method}"
            )

        if fill_method == "constant":

            if fill_value is None:
                raise ValueError(
                    "fill_value is required for constant filling."
                )

            numeric_columns = [
                column
                for column in cleaned_df.columns
                if pd.api.types.is_numeric_dtype(
                    cleaned_df[column]
                )
            ]

            has_numeric_missing = any(
                cleaned_df[column].isna().any()
                for column in numeric_columns
            )

            if (
                has_numeric_missing
                and not isinstance(fill_value, Number)
            ):
                raise TypeError(
                    "A numeric fill_value is required "
                    "for columns with numeric data."
                )

            cleaned_df = cleaned_df.fillna(fill_value)

        else:

            for column in cleaned_df.columns:

                if not cleaned_df[column].isna().any():
                    continue

                series = cleaned_df[column]

                if fill_method == "mean":
                    if not pd.api.types.is_numeric_dtype(series):
                        raise TypeError(
                            f"Mean requires numeric column: {column}"
                        )

                    replacement = series.mean()

                elif fill_method == "median":
                    if not pd.api.types.is_numeric_dtype(series):
                        raise TypeError(
                            f"Median requires numeric column: {column}"
                        )

                    replacement = series.median()

                else:
                    modes = series.mode(dropna=True)

                    if modes.empty:
                        raise ValueError(
                            f"Cannot calculate mode for column: {column}"
                        )

                    replacement = modes.iloc[0]

                if pd.isna(replacement):
                    raise ValueError(
                        f"Could not calculate replacement for: {column}"
                    )

                cleaned_df[column] = series.fillna(replacement)

    missing_after = int(
        cleaned_df.isna().sum().sum()
    )

    report = {
        "operation": "handle_missing_values",
        "strategy": strategy,
        "missing_before": missing_before,
        "missing_after": missing_after,
        "rows_before": len(df),
        "rows_after": len(cleaned_df),
    }

    return cleaned_df, report


def clean_dataset(
    df: pd.DataFrame,
    trim_strings: bool = True,
    remove_duplicate_rows: bool = True,
    missing_strategy: str = "report",
    fill_value=None,
    fill_method: str = "constant"
) -> tuple[pd.DataFrame, dict]:

    if not isinstance(df, pd.DataFrame):
        raise TypeError("Input must be a pandas DataFrame.")

    cleaned_df = df.copy()
    steps_report = []

    missing_before = int(
        df.isna().sum().sum()
    )

    rows_before = len(df)

    # Step 1: Trim whitespace
    if trim_strings:
        cleaned_df, step_report = trim_whitespace(
            cleaned_df
        )

        steps_report.append(step_report)

    # Step 2: Remove duplicates
    if remove_duplicate_rows:
        cleaned_df, step_report = remove_duplicates(
            cleaned_df
        )

        steps_report.append(step_report)

    # Step 3: Handle missing values
    cleaned_df, step_report = handle_missing_values(
        cleaned_df,
        strategy=missing_strategy,
        fill_value=fill_value,
        fill_method=fill_method
    )

    steps_report.append(step_report)

    missing_after = int(
        cleaned_df.isna().sum().sum()
    )

    report = {
        "operation": "clean_dataset",
        "rows_before": rows_before,
        "rows_after": len(cleaned_df),
        "missing_before": missing_before,
        "missing_after": missing_after,
        "steps": steps_report
    }

    return cleaned_df, report
