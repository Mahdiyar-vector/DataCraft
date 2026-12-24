
import json
from pathlib import Path


class ConfigError(Exception):
    """Raised when configuration loading or validation fails."""
    pass


REQUIRED_SECTIONS = {
    "project",
    "paths",
    "logging",
    "cleaning",
    "validation"
}

REQUIRED_PATHS = {
    "input_file",
    "output_file",
    "report_file",
    "log_file"
}

VALID_LOG_LEVELS = {
    "DEBUG",
    "INFO",
    "WARNING",
    "ERROR",
    "CRITICAL"
}


def _validate_config(config: dict) -> None:
    """Validate the structure and essential values of configuration."""

    missing_sections = REQUIRED_SECTIONS - config.keys()

    if missing_sections:
        raise ConfigError(
            f"Missing configuration sections: "
            f"{sorted(missing_sections)}"
        )

    for section in REQUIRED_SECTIONS:
        if not isinstance(config[section], dict):
            raise ConfigError(
                f"Configuration section '{section}' must be a dictionary."
            )

    missing_paths = REQUIRED_PATHS - config["paths"].keys()

    if missing_paths:
        raise ConfigError(
            f"Missing required paths: {sorted(missing_paths)}"
        )

    for key, value in config["paths"].items():
        if not isinstance(value, str) or not value.strip():
            raise ConfigError(
                f"Path '{key}' must be a non-empty string."
            )

    log_level = config["logging"].get("level")

    if not isinstance(log_level, str) or log_level.upper() not in VALID_LOG_LEVELS:
        raise ConfigError(
            f"Invalid logging level: {log_level}"
        )

    cleaning = config["cleaning"]

    for key in ("trim_strings", "remove_duplicate_rows"):
        if key in cleaning and not isinstance(cleaning[key], bool):
            raise ConfigError(
                f"Cleaning option '{key}' must be a boolean."
            )

    if "missing_strategy" in cleaning:
        strategy = cleaning["missing_strategy"]

        valid_strategies = {
            "drop",
            "mean",
            "median",
            "mode"
        }

        if (
            not isinstance(strategy, str)
            or strategy not in valid_strategies
        ):
            raise ConfigError(
                f"Invalid missing_strategy value: {strategy}"
            )

    validation = config["validation"]

    if "required_columns" not in validation:
        raise ConfigError(
            "Validation section must contain 'required_columns'."
        )

    required_columns = validation["required_columns"]

    if not isinstance(required_columns, list):
        raise ConfigError(
            "'required_columns' must be a list."
        )

    if not all(
        isinstance(column, str) and column.strip()
        for column in required_columns
    ):
        raise ConfigError(
            "Every required column must be a non-empty string."
        )

    if not isinstance(validation.get("columns"), dict):
        raise ConfigError(
            "'columns' must be a dictionary."
        )


def load_config(config_path: str | Path) -> dict:
    """Load and validate configuration from a JSON file."""

    if not isinstance(config_path, (str, Path)):
        raise TypeError(
            "Configuration path must be a string or Path."
        )

    path = Path(config_path)

    if path.suffix.lower() != ".json":
        raise ConfigError(
            "Configuration file must have a JSON extension."
        )

    try:
        with path.open("r", encoding="utf-8") as file:
            config = json.load(file)

    except FileNotFoundError as exc:
        raise ConfigError(
            f"Configuration file not found: {path}"
        ) from exc

    except json.JSONDecodeError as exc:
        raise ConfigError(
            f"Invalid JSON configuration: {exc}"
        ) from exc

    except OSError as exc:
        raise ConfigError(
            f"Failed to read configuration file: {exc}"
        ) from exc

    if not isinstance(config, dict):
        raise ConfigError(
            "Configuration root must be a dictionary."
        )

    _validate_config(config)

    return config
