
import pytest
import logging

from datacraft.core.logger import setup_logger


def test_setup_logger_returns_logger(tmp_path):
    log_file = tmp_path / "logs" / "test.log"

    logger = setup_logger(
        name="test_logger_returns",
        log_file=log_file
    )

    assert isinstance(logger, logging.Logger)
    assert logger.name == "test_logger_returns"


def test_logger_creates_log_file(tmp_path):
    log_file = tmp_path / "nested" / "test.log"

    logger = setup_logger(
        name="test_logger_file",
        log_file=log_file
    )

    logger.info("Test message")

    assert log_file.exists()


def test_logger_writes_message_to_file(tmp_path):
    log_file = tmp_path / "test.log"

    logger = setup_logger(
        name="test_logger_message",
        log_file=log_file
    )

    logger.info("DataCraft test message")

    for handler in logger.handlers:
        handler.flush()

    content = log_file.read_text(encoding="utf-8")

    assert "DataCraft test message" in content
    assert "INFO" in content


def test_logger_does_not_duplicate_handlers(tmp_path):
    log_file = tmp_path / "test.log"

    logger = setup_logger(
        name="test_logger_duplicate",
        log_file=log_file
    )

    initial_handler_count = len(logger.handlers)

    setup_logger(
        name="test_logger_duplicate",
        log_file=log_file
    )

    assert len(logger.handlers) == initial_handler_count


def test_logger_respects_log_level(tmp_path):
    log_file = tmp_path / "test.log"

    logger = setup_logger(
        name="test_logger_level",
        log_file=log_file,
        level=logging.WARNING
    )

    logger.info("This should not appear")
    logger.warning("This warning should appear")

    for handler in logger.handlers:
        handler.flush()

    content = log_file.read_text(encoding="utf-8")

    assert "This warning should appear" in content
    assert "This should not appear" not in content


def test_logger_does_not_propagate(tmp_path):
    log_file = tmp_path / "test.log"

    logger = setup_logger(
        name="test_logger_propagation",
        log_file=log_file
    )

    assert logger.propagate is False


def test_logger_rotates_files(tmp_path):
    log_file = tmp_path / "logs" / "app.log"

    logger = setup_logger(
        name="rotation_test_logger",
        log_file=str(log_file),
        level=logging.INFO,
        max_bytes=200,
        backup_count=2
    )

    try:
        # Generate enough logs to trigger rotation
        for i in range(30):
            logger.info(
                "This is a test log message number %s",
                i
            )

        # Check that backup files were created
        backup_1 = tmp_path / "logs" / "app.log.1"
        backup_2 = tmp_path / "logs" / "app.log.2"

        assert log_file.exists()
        assert backup_1.exists()
        assert backup_2.exists()

    finally:
        # Clean up logger handlers
        for handler in logger.handlers[:]:
            handler.close()
            logger.removeHandler(handler)


def test_logger_updates_level(tmp_path):
    log_file = tmp_path / "app.log"

    logger = setup_logger(
        name="level_update_test",
        log_file=str(log_file),
        level=logging.INFO
    )

    try:
        setup_logger(
            name="level_update_test",
            log_file=str(log_file),
            level=logging.DEBUG
        )

        assert logger.level == logging.DEBUG

        logger.debug("Debug message")

        for handler in logger.handlers:
            handler.flush()

        content = log_file.read_text(encoding="utf-8")

        assert "Debug message" in content

    finally:
        for handler in logger.handlers[:]:
            handler.close()
            logger.removeHandler(handler)


def test_logger_updates_file_path(tmp_path):
    first_log = tmp_path / "first.log"
    second_log = tmp_path / "second.log"

    logger = setup_logger(
        name="path_update_test",
        log_file=str(first_log)
    )

    try:
        setup_logger(
            name="path_update_test",
            log_file=str(second_log)
        )

        logger.info("Updated file path")

        for handler in logger.handlers:
            handler.flush()

        assert first_log.exists()
        assert second_log.exists()

        content = second_log.read_text(encoding="utf-8")

        assert "Updated file path" in content

        assert len(logger.handlers) == 2

    finally:
        for handler in logger.handlers[:]:
            handler.close()
            logger.removeHandler(handler)


def test_logger_rejects_invalid_name():
    with pytest.raises(ValueError):
        setup_logger(name="")


def test_logger_rejects_invalid_max_bytes():
    with pytest.raises(ValueError):
        setup_logger(
            name="invalid_max_bytes_test",
            max_bytes=-100
        )


def test_logger_rejects_invalid_backup_count():
    with pytest.raises(ValueError):
        setup_logger(
            name="invalid_backup_count_test",
            backup_count=-1
        )


def test_logger_rejects_boolean_max_bytes():
    with pytest.raises(ValueError):
        setup_logger(
            name="boolean_max_bytes_test",
            max_bytes=True
        )


def test_logger_rejects_float_backup_count():
    with pytest.raises(ValueError):
        setup_logger(
            name="float_backup_count_test",
            backup_count=2.5
        )


def test_logger_rejects_string_level():
    with pytest.raises(TypeError):
        setup_logger(
            name="string_level_test",
            level="DEBUG"
        )
