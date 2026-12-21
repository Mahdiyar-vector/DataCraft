from pathlib import Path
import pandas as pd

SUPPORTED_FORMATS = {'.csv', '.xlsx'}


class DataLoadError(Exception):
    pass


def load_dataset(file_path: str | Path) -> pd.DataFrame:

    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(
            f'File {path} did not found'
        )

    if not path.is_file():
        raise DataLoadError(
            f'Path is not a File: {path}'
        )

    if path.suffix.lower() not in SUPPORTED_FORMATS:
        raise DataLoadError(
            f'Unsupported File: {path.suffix}'
        )

    try:
        # load csv
        if path.suffix.lower() == '.csv':
            df = pd.read_csv(
                path,
                encoding="utf-8-sig",
                low_memory=False,
            )
        else:
            df = pd.read_excel(path)

    except pd.errors.EmptyDataError as error:
        raise DataLoadError(
            "The CSV file is empty."
        ) from error

    except (UnicodeDecodeError, pd.errors.ParserError,
            OSError, ValueError) as error:
        raise DataLoadError(
            f"Could not read the dataset: {error}"
        ) from error

    return df
