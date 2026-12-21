
import pandas as pd


EMAIL_PATTERN = r"[^@\s]+@[^@\s]+\.[^@\s]+"

SUPPORTED_COLUMN_RULES = {
    "not_null",
    "unique",
    "type",
    "min",
    "max",
    "allowed_values",
    "format",
}


def validate_dataset(
    df: pd.DataFrame,
    rules: dict
) -> dict:
    """
    Validate a DataFrame against user-defined rules.

    Returns a report containing validation issues.
    Does not modify the original DataFrame.
    """

    if not isinstance(df, pd.DataFrame):
        raise TypeError("Input must be a pandas DataFrame.")

    if not isinstance(rules, dict):
        raise TypeError("Rules must be a dictionary.")

    required_columns = rules.get("required_columns", [])
    column_rules = rules.get("columns", {})

    if not isinstance(required_columns, list):
        raise TypeError("'required_columns' must be a list.")

    if not isinstance(column_rules, dict):
        raise TypeError("'columns' must be a dictionary.")

    issues = []

    def add_issue(
        column,
        rule,
        invalid_indices,
        message
    ):
        issues.append({
            "column": column,
            "rule": rule,
            "invalid_count": len(invalid_indices),
            "row_indices": invalid_indices,
            "message": message,
        })

    # Check required columns
    for column in required_columns:
        if column not in df.columns:
            add_issue(
                column,
                "required_column",
                [],
                f"Required column '{column}' is missing."
            )

    # Validate individual columns
    for column, column_config in column_rules.items():

        if not isinstance(column_config, dict):
            raise TypeError(
                f"Rules for '{column}' must be a dictionary."
            )

        unknown_rules = (
            set(column_config) - SUPPORTED_COLUMN_RULES
        )

        if unknown_rules:
            raise ValueError(
                f"Unsupported rules for '{column}': "
                f"{unknown_rules}"
            )

        if column not in df.columns:
            continue

        series = df[column]

        # 1. Not-null validation
        if column_config.get("not_null", False):
            invalid = series.index[series.isna()].tolist()

            if invalid:
                add_issue(
                    column,
                    "not_null",
                    invalid,
                    "This column contains missing values."
                )

        # 2. Unique validation
        if column_config.get("unique", False):
            duplicate_mask = (
                series.notna()
                & series.duplicated(keep=False)
            )

            invalid = series.index[duplicate_mask].tolist()

            if invalid:
                add_issue(
                    column,
                    "unique",
                    invalid,
                    "This column contains duplicate values."
                )

        # 3. Type validation
        expected_type = column_config.get("type")

        if expected_type:
            non_null = series.notna()

            if expected_type == "string":
                valid_mask = series.map(
                    lambda value: isinstance(value, str)
                )

            elif expected_type in {"numeric", "integer"}:
                numeric_values = pd.to_numeric(
                    series,
                    errors="coerce"
                )

                valid_mask = numeric_values.notna()

                if expected_type == "integer":
                    valid_mask &= (
                        numeric_values % 1 == 0
                    )

            else:
                raise ValueError(
                    f"Unsupported data type: {expected_type}"
                )

            invalid_mask = non_null & ~valid_mask
            invalid = series.index[invalid_mask].tolist()

            if invalid:
                add_issue(
                    column,
                    "type",
                    invalid,
                    f"Values must have type '{expected_type}'."
                )

        # Numeric conversion for range checks
        numeric_values = pd.to_numeric(
            series,
            errors="coerce"
        )

        # 4. Minimum value validation
        if "min" in column_config:
            minimum = column_config["min"]

            invalid_mask = (
                series.notna()
                & (
                    numeric_values.isna()
                    | (numeric_values < minimum)
                )
            )

            invalid = series.index[invalid_mask].tolist()

            if invalid:
                add_issue(
                    column,
                    "min",
                    invalid,
                    f"Values must be at least {minimum}."
                )

        # 5. Maximum value validation
        if "max" in column_config:
            maximum = column_config["max"]

            invalid_mask = (
                series.notna()
                & (
                    numeric_values.isna()
                    | (numeric_values > maximum)
                )
            )

            invalid = series.index[invalid_mask].tolist()

            if invalid:
                add_issue(
                    column,
                    "max",
                    invalid,
                    f"Values must not exceed {maximum}."
                )

        # 6. Allowed values validation
        if "allowed_values" in column_config:
            allowed = column_config["allowed_values"]

            if not isinstance(allowed, list):
                raise TypeError(
                    "'allowed_values' must be a list."
                )

            invalid_mask = (
                series.notna()
                & ~series.isin(allowed)
            )

            invalid = series.index[invalid_mask].tolist()

            if invalid:
                add_issue(
                    column,
                    "allowed_values",
                    invalid,
                    "Column contains values outside the allowed set."
                )

        # 7. Format validation
        if column_config.get("format") == "email":
            valid_mask = series.astype("string").str.fullmatch(
                EMAIL_PATTERN,
                na=False
            )

            invalid_mask = series.notna() & ~valid_mask
            invalid = series.index[invalid_mask].tolist()

            if invalid:
                add_issue(
                    column,
                    "format",
                    invalid,
                    "Column contains invalid email addresses."
                )

        elif column_config.get("format") is not None:
            raise ValueError(
                f"Unsupported format: {column_config['format']}"
            )

    return {
        "is_valid": len(issues) == 0,
        "total_issues": len(issues),
        "issues": issues,
    }
