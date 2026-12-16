# Testing Logging Helpers

Python's `logging` module stores loggers in a single global registry. If a test attaches a handler or changes a log level without cleaning up, it can leak into later tests — and an unclosed `FileHandler` can block temporary folder cleanup on Windows.

This guide gives you copy-paste patterns for testing logging helpers cleanly with `pytest`, `tmp_path`, `caplog`, and isolated logger fixtures.

## Quick start (copy-paste)

### 1. Testing a file-based logging helper with `tmp_path`

Always write logs inside `tmp_path` and close any handlers attached to the logger before the test ends:

```python
import logging
from uuid import uuid4

from py_simple.easy_logging import log_to_file, read_recent_log_lines, setup_file_logger


def test_log_to_file_appends_entry(tmp_path):
    log_file = tmp_path / "app.log"

    log_to_file(str(log_file), "Server started")

    lines = read_recent_log_lines(str(log_file), line_count=5)
    assert len(lines) == 1
    assert "Server started" in lines[0]


def test_setup_file_logger_writes_and_cleans_up(tmp_path):
    log_file = tmp_path / "service.log"
    logger_name = f"test-service-{uuid4().hex}"

    logger = setup_file_logger(str(log_file), level="INFO", name=logger_name)
    try:
        logger.info("Ready")
        for handler in logger.handlers:
            handler.flush()
    finally:
        for handler in list(logger.handlers):
            logger.removeHandler(handler)
            handler.close()
        logging.Logger.manager.loggerDict.pop(logger_name, None)

    assert "Ready" in log_file.read_text(encoding="utf-8")
```

### 2. Testing log levels and output without touching disk

Use a `pytest` fixture with a unique `uuid4()` logger name and an in-memory `io.StringIO()` handler (the same pattern used in `tests/test_logging.py`):

```python
import io
import logging
from uuid import uuid4

import pytest

from py_simple.easy_logging import temporary_log_level


@pytest.fixture
def isolated_logger():
    """Create a fresh logger that leaves global logging state untouched."""
    logger = logging.getLogger(f"test-logger-{uuid4().hex}")
    logger.setLevel(logging.WARNING)
    logger.propagate = False
    stream = io.StringIO()
    handler = logging.StreamHandler(stream)
    handler.setFormatter(logging.Formatter("%(levelname)s: %(message)s"))
    logger.addHandler(handler)
    try:
        yield logger, stream
    finally:
        logger.removeHandler(handler)
        handler.close()
        logging.Logger.manager.loggerDict.pop(logger.name, None)


def test_temporary_log_level_restores_original_level(isolated_logger):
    logger, stream = isolated_logger

    logger.debug("hidden before")
    with temporary_log_level(logger, "debug"):
        logger.debug("visible inside")
    logger.debug("hidden after")

    assert logger.level == logging.WARNING
    assert stream.getvalue() == "DEBUG: visible inside\n"
```

### 3. Capturing standard `logging` records with `caplog`

When a helper emits records through a normal propagating logger, pytest's built-in `caplog` fixture captures them directly:

```python
import logging


def test_records_captured_with_caplog(caplog):
    logger = logging.getLogger("my_helper_demo")

    with caplog.at_level(logging.INFO, logger="my_helper_demo"):
        logger.info("Step 1 complete")
        logger.warning("Retrying request")

    assert "Step 1 complete" in caplog.text
    assert any(r.levelname == "WARNING" for r in caplog.records)
```

## Run your logging tests

=== "Using uv"
    ```bash
    uv run pytest tests/test_logging.py -v
    ```

=== "Using pip"
    ```bash
    pytest tests/test_logging.py -v
    ```

## Rules of thumb

- **Give every test logger a unique name** (`f"test-name-{uuid4().hex}"`) so parallel or repeated runs never collide on the same `logging.Logger` instance.
- **Always remove and close handlers in a `finally:` block** — open `FileHandler` objects keep file locks on Windows and can cause `PermissionError` during `tmp_path` teardown.
- **Set `logger.propagate = False`** on isolated fixture loggers so test messages do not leak into pytest's root logger output.
- **Prefer `caplog.at_level(...)`** over mutating `logging.getLogger().setLevel(...)` globally.

## Related guides

- [Keeping Tests Isolated](test_isolation_template.md) — using `tmp_path` and `monkeypatch` safely
- [Testing Exceptions](testing_exceptions_template.md) — asserting on invalid log levels or missing files
- [Terminal & CLI Testing](terminal_tests_template.md) — capturing stdout/stderr with `capsys`
