
import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path


def setup_logger(
    name: str = "datacraft",
    log_file: str = "logs/datacraft.log",
    level: int = logging.INFO,
    max_bytes: int = 5 * 1024 * 1024,
    backup_count: int = 3
) -> logging.Logger:

    # Validate logger name
    if not isinstance(name, str) or not name.strip():
        raise ValueError(
            "Logger name must be a non-empty string."
        )

    # Validate logging level
    if not isinstance(level, int) or isinstance(level, bool):
        raise TypeError(
            "Logging level must be an integer."
        )

    # Validate maximum file size
    if not isinstance(max_bytes, int) or isinstance(max_bytes, bool):
        raise ValueError(
            "max_bytes must be a positive integer."
        )

    if max_bytes <= 0:
        raise ValueError(
            "max_bytes must be greater than zero."
        )

    # Validate backup count
    if not isinstance(backup_count, int) or isinstance(backup_count, bool):
        raise ValueError(
            "backup_count must be a non-negative integer."
        )

    if backup_count < 0:
        raise ValueError(
            "backup_count cannot be negative."
        )

    logger = logging.getLogger(name)

    # Remove previously managed handlers
    managed_handlers = getattr(
        logger,
        "_datacraft_handlers",
        []
    )

    for handler in managed_handlers:
        logger.removeHandler(handler)
        handler.close()

    logger.setLevel(level)
    logger.propagate = False

    formatter = logging.Formatter(
        fmt="%(asctime)s | %(levelname)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )

    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(level)
    console_handler.setFormatter(formatter)

    # Rotating file handler
    log_path = Path(log_file)

    log_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    file_handler = RotatingFileHandler(
        log_path,
        maxBytes=max_bytes,
        backupCount=backup_count,
        encoding="utf-8"
    )

    file_handler.setLevel(level)
    file_handler.setFormatter(formatter)

    logger.addHandler(console_handler)
    logger.addHandler(file_handler)

    # Track DataCraft handlers
    logger._datacraft_handlers = [
        console_handler,
        file_handler
    ]

    return logger
