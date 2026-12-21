
from pathlib import Path

import pandas as pd


class DataExportError(Exception):
    """Raised when dataset export fails."""
    pass


def save_dataset(
    df: pd.DataFrame,
    output_path: str
) -> dict:

    if not isinstance(df, pd.DataFrame):
        raise TypeError(
            "Input must be a pandas DataFrame."
        )

    if not isinstance(output_path, (str, Path)):
        raise TypeError(
            "Output path must be a string or Path."
        )

    path = Path(output_path)

    if path.suffix.lower() not in {".csv", ".xlsx"}:
        raise ValueError(
            f"Unsupported output format: {path.suffix}"
        )

    try:
        path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        if path.suffix.lower() == ".csv":
            df.to_csv(
                path,
                index=False,
                encoding="utf-8-sig"
            )

        elif path.suffix.lower() == ".xlsx":
            df.to_excel(
                path,
                index=False
            )

    except Exception as exc:
        raise DataExportError(
            f"Failed to export dataset: {exc}"
        ) from exc

    return {
        "operation": "save_dataset",
        "file_path": str(path),
        "format": path.suffix.lower().replace(".", ""),
        "rows_saved": len(df),
        "columns_saved": len(df.columns)
    }
