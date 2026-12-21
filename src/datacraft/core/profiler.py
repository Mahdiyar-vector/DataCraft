
import pandas as pd


def profile_dataset(df: pd.DataFrame) -> dict:

    if not isinstance(df, pd.DataFrame):
        raise TypeError("Input must be a pandas DataFrame.")

    if df.empty:
        raise ValueError("Cannot profile an empty dataset.")

    total_rows = len(df)
    total_columns = len(df.columns)

    # Overall dataset information
    report = {
        "overview": {
            "total_rows": total_rows,
            "total_columns": total_columns,
            "duplicate_rows": int(df.duplicated().sum()),
            "memory_usage_bytes": int(
                df.memory_usage(deep=True).sum()
            ),
        },
        "columns": {}
    }

    # Analyze each column
    for column in df.columns:
        series = df[column]

        missing_count = int(series.isna().sum())

        column_info = {
            "data_type": str(series.dtype),
            "missing_count": missing_count,
            "missing_percentage": round(
                (missing_count / total_rows) * 100, 2
            ),
            "unique_count": int(series.nunique()),
            "sample_values": (
                series.dropna()
                .astype(str)
                .drop_duplicates()
                .head(5)
                .tolist()
            ),
        }

        # Calculate statistics for numeric columns
        if pd.api.types.is_numeric_dtype(series):
            numeric_stats = {}

            for stat_name, value in {
                "minimum": series.min(),
                "maximum": series.max(),
                "mean": series.mean(),
                "median": series.median(),
            }.items():
                numeric_stats[stat_name] = (
                    None if pd.isna(value) else float(value)
                )

            column_info["statistics"] = numeric_stats

        report["columns"][str(column)] = column_info

    return report
