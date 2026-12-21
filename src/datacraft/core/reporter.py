
import json
from pathlib import Path


class ReportSaveError(Exception):
    """Raised when saving a report fails."""
    pass


def save_json_report(
    report: dict,
    output_path: str
) -> dict:

    if not isinstance(report, dict):
        raise TypeError(
            "Report must be a dictionary."
        )

    if not isinstance(output_path, (str, Path)):
        raise TypeError(
            "Output path must be a string or Path."
        )

    path = Path(output_path)

    if path.suffix.lower() != ".json":
        raise ValueError(
            "Report must be saved as a JSON file."
        )

    try:
        path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        with path.open(
            "w",
            encoding="utf-8"
        ) as file:
            json.dump(
                report,
                file,
                indent=4,
                ensure_ascii=False,
                default=str
            )

    except (OSError, TypeError, ValueError) as exc:
        raise ReportSaveError(
            f"Failed to save report: {exc}"
        ) from exc

    return {
        "operation": "save_json_report",
        "file_path": str(path),
        "format": "json",
        "status": "success"
    }
