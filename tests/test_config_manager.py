
import json
import pytest

from datacraft.core.config_manager import (
    ConfigError,
    load_config
)


@pytest.fixture
def valid_config():
    return {
        "project": {
            "name": "DataCraft",
            "version": "1.0.0"
        },
        "paths": {
            "input_file": "data/input.csv",
            "output_file": "output/cleaned.csv",
            "report_file": "reports/report.json",
            "log_file": "logs/app.log"
        },
        "logging": {
            "level": "INFO"
        },
        "cleaning": {
            "trim_strings": True,
            "remove_duplicate_rows": True,
            "missing_strategy": "drop"
        },
        "validation": {
            "required_columns": ["name", "email"],
            "columns": {}
        }
    }


def test_load_valid_config(tmp_path, valid_config):
    config_file = tmp_path / "settings.json"

    config_file.write_text(
        json.dumps(valid_config),
        encoding="utf-8"
    )

    result = load_config(config_file)

    assert result == valid_config


def test_load_config_with_string_path(tmp_path, valid_config):
    config_file = tmp_path / "settings.json"

    config_file.write_text(
        json.dumps(valid_config),
        encoding="utf-8"
    )

    result = load_config(str(config_file))

    assert result["project"]["name"] == "DataCraft"


def test_missing_config_file(tmp_path):
    config_file = tmp_path / "missing.json"

    with pytest.raises(ConfigError):
        load_config(config_file)


def test_invalid_json_file(tmp_path):
    config_file = tmp_path / "settings.json"

    config_file.write_text(
        "{ invalid json }",
        encoding="utf-8"
    )

    with pytest.raises(ConfigError):
        load_config(config_file)


def test_config_root_must_be_dictionary(tmp_path):
    config_file = tmp_path / "settings.json"

    config_file.write_text(
        json.dumps(["DataCraft", "1.0.0"]),
        encoding="utf-8"
    )

    with pytest.raises(ConfigError):
        load_config(config_file)


def test_missing_required_section(tmp_path, valid_config):
    del valid_config["paths"]

    config_file = tmp_path / "settings.json"

    config_file.write_text(
        json.dumps(valid_config),
        encoding="utf-8"
    )

    with pytest.raises(ConfigError):
        load_config(config_file)


def test_invalid_logging_level(tmp_path, valid_config):
    valid_config["logging"]["level"] = "INVALID"

    config_file = tmp_path / "settings.json"

    config_file.write_text(
        json.dumps(valid_config),
        encoding="utf-8"
    )

    with pytest.raises(ConfigError):
        load_config(config_file)


def test_missing_required_path(tmp_path, valid_config):
    del valid_config["paths"]["input_file"]

    config_file = tmp_path / "settings.json"

    config_file.write_text(
        json.dumps(valid_config),
        encoding="utf-8"
    )

    with pytest.raises(ConfigError):
        load_config(config_file)


def test_empty_path_value(tmp_path, valid_config):
    valid_config["paths"]["input_file"] = "   "

    config_file = tmp_path / "settings.json"
    config_file.write_text(
        json.dumps(valid_config),
        encoding="utf-8"
    )

    with pytest.raises(ConfigError):
        load_config(config_file)


def test_invalid_cleaning_boolean(tmp_path, valid_config):
    valid_config["cleaning"]["trim_strings"] = "yes"

    config_file = tmp_path / "settings.json"
    config_file.write_text(
        json.dumps(valid_config),
        encoding="utf-8"
    )

    with pytest.raises(ConfigError):
        load_config(config_file)


def test_invalid_missing_strategy(tmp_path, valid_config):
    valid_config["cleaning"]["missing_strategy"] = ["drop"]

    config_file = tmp_path / "settings.json"
    config_file.write_text(
        json.dumps(valid_config),
        encoding="utf-8"
    )

    with pytest.raises(ConfigError):
        load_config(config_file)


def test_required_columns_must_contain_strings(tmp_path, valid_config):
    valid_config["validation"]["required_columns"] = [
        "name",
        123
    ]

    config_file = tmp_path / "settings.json"
    config_file.write_text(
        json.dumps(valid_config),
        encoding="utf-8"
    )

    with pytest.raises(ConfigError):
        load_config(config_file)


def test_invalid_config_path_type():
    with pytest.raises(TypeError):
        load_config(123)


def test_config_file_must_have_json_extension(tmp_path):
    config_file = tmp_path / "settings.txt"
    config_file.write_text("{}", encoding="utf-8")

    with pytest.raises(ConfigError):
        load_config(config_file)
