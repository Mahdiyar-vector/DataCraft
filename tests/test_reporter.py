
import json
from pathlib import Path

import pytest

from datacraft.core.reporter import (
    save_json_report,
    ReportSaveError,
)


def test_save_json_report_successfully(tmp_path):
    report = {
        "project": "DataCraft",
        "rows": 100,
        "columns": 5,
        "status": "success",
    }

    output_path = tmp_path / "reports" / "report.json"

    result = save_json_report(report, output_path)

    assert output_path.exists()
    assert result["status"] == "success"
    assert result["format"] == "json"
    assert result["operation"] == "save_json_report"


def test_save_json_report_preserves_persian_text(tmp_path):
    report = {
        "message": "گزارش با موفقیت ذخیره شد"
    }

    output_path = tmp_path / "report.json"

    save_json_report(report, output_path)

    content = output_path.read_text(encoding="utf-8")

    assert "گزارش با موفقیت ذخیره شد" in content

    loaded_report = json.loads(content)
    assert loaded_report["message"] == "گزارش با موفقیت ذخیره شد"


def test_save_json_report_creates_parent_directory(tmp_path):
    report = {"status": "success"}

    output_path = tmp_path / "new_folder" / "nested" / "report.json"

    save_json_report(report, output_path)

    assert output_path.exists()
    assert output_path.parent.is_dir()


def test_save_json_report_rejects_non_dictionary():
    with pytest.raises(TypeError, match="Report must be a dictionary"):
        save_json_report(["invalid", "report"], "report.json")


def test_save_json_report_rejects_non_json_extension(tmp_path):
    report = {"status": "success"}

    output_path = tmp_path / "report.txt"

    with pytest.raises(ValueError, match="Report must be saved as a JSON file"):
        save_json_report(report, output_path)


def test_save_json_report_handles_file_system_error(tmp_path, monkeypatch):
    report = {"status": "success"}

    output_path = tmp_path / "report.json"

    def mock_open(*args, **kwargs):
        raise OSError("Simulated file system error")

    monkeypatch.setattr(Path, "open", mock_open)

    with pytest.raises(ReportSaveError, match="Failed to save report"):
        save_json_report(report, output_path)
