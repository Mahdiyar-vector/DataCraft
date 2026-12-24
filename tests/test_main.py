
import json
import logging
from pathlib import Path

import main


def test_get_project_settings_loads_json_and_resolves_paths(
    tmp_path,
    monkeypatch
):
    config = {
        "project": {
            "name": "DataCraft",
            "version": "1.0.0"
        },
        "paths": {
            "input_file": "data/input.csv",
            "output_file": "output/result.csv",
            "report_file": "reports/report.json",
            "log_file": "logs/app.log"
        },
        "logging": {
            "level": "DEBUG"
        },
        "cleaning": {
            "trim_strings": True,
            "remove_duplicate_rows": False,
            "missing_strategy": "drop"
        },
        "validation": {
            "required_columns": ["name", "email"],
            "columns": {}
        }
    }

    config_file = tmp_path / "settings.json"

    config_file.write_text(
        json.dumps(config),
        encoding="utf-8"
    )

    monkeypatch.setattr(
        main,
        "PROJECT_ROOT",
        tmp_path
    )

    monkeypatch.setattr(
        main,
        "CONFIG_FILE",
        config_file
    )

    loaded_config, paths = main.get_project_settings()

    assert loaded_config == config

    assert paths["input_file"] == (
        tmp_path / "data" / "input.csv"
    )

    assert paths["output_file"] == (
        tmp_path / "output" / "result.csv"
    )

    assert paths["report_file"] == (
        tmp_path / "reports" / "report.json"
    )

    assert paths["log_file"] == (
        tmp_path / "logs" / "app.log"
    )


def test_main_passes_cleaning_settings(monkeypatch):
    received_settings = {}

    # Mock configuration
    config = {
        "project": {
            "name": "DataCraft",
            "version": "1.0.0"
        },
        "paths": {
            "input_file": "input.csv",
            "output_file": "output.csv",
            "report_file": "report.json",
            "log_file": "app.log"
        },
        "logging": {
            "level": "INFO"
        },
        "cleaning": {
            "trim_strings": False,
            "remove_duplicate_rows": False,
            "missing_strategy": "median"
        },
        "validation": {
            "required_columns": ["name"],
            "columns": {}
        }
    }

    paths = {
        "input_file": Path("input.csv"),
        "output_file": Path("output.csv"),
        "report_file": Path("report.json"),
        "log_file": Path("app.log")
    }

    # Mock project settings
    monkeypatch.setattr(
        main,
        "get_project_settings",
        lambda: (config, paths)
    )

    # Mock logger
    class MockLogger:
        def info(self, *args, **kwargs):
            pass

        def warning(self, *args, **kwargs):
            pass

        def exception(self, *args, **kwargs):
            pass

    monkeypatch.setattr(
        main,
        "setup_logger",
        lambda **kwargs: MockLogger()
    )

    # Mock dataset loading
    class MockDataFrame:
        def head(self):
            return "Mock DataFrame"

    monkeypatch.setattr(
        main,
        "load_dataset",
        lambda path: MockDataFrame()
    )

    # Mock profiling
    monkeypatch.setattr(
        main,
        "profile_dataset",
        lambda df: {"overview": {}}
    )

    # Mock validation
    monkeypatch.setattr(
        main,
        "validate_dataset",
        lambda df, rules: {
            "is_valid": True,
            "total_issues": 0,
            "issues": []
        }
    )

    # Mock cleaning
    def fake_clean_dataset(
        df,
        trim_strings,
        remove_duplicate_rows,
        missing_strategy
    ):
        received_settings["trim_strings"] = trim_strings
        received_settings["remove_duplicate_rows"] = (
            remove_duplicate_rows
        )
        received_settings["missing_strategy"] = missing_strategy

        return (
            "cleaned_dataset",
            {
                "rows_before": 5,
                "rows_after": 5,
                "missing_before": 0,
                "missing_after": 0,
                "steps": []
            }
        )

    monkeypatch.setattr(
        main,
        "clean_dataset",
        fake_clean_dataset
    )

    # Mock export
    monkeypatch.setattr(
        main,
        "save_dataset",
        lambda df, path: {
            "file_path": str(path),
            "format": "csv",
            "rows_saved": 5,
            "columns_saved": 3
        }
    )

    # Mock JSON report
    monkeypatch.setattr(
        main,
        "save_json_report",
        lambda report, path: {
            "file_path": str(path),
            "format": "json",
            "status": "success"
        }
    )

    # Execute main
    main.main()

    # Verify cleaning settings
    assert received_settings == {
        "trim_strings": False,
        "remove_duplicate_rows": False,
        "missing_strategy": "median"
    }
