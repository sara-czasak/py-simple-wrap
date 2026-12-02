"""
easy_logging is meant to simplify logging code blocks and function calls.
Built on top of the logging module, it handles start, success, and error
messages without repeating try/except blocks.

Configure logging in your application before using these helpers, for
example with logging.basicConfig(level=logging.INFO).
"""

import logging
import os
import re
from collections import deque
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from functools import wraps
from inspect import signature
from typing import ParamSpec, TypeVar

P = ParamSpec("P")
R = TypeVar("R")


@contextmanager
def log_step(message: str) -> Iterator[None]:
    """
    Logs the start, successful completion, or failure of a code block.

    Writes "Starting:" and "Finished:" messages at INFO level. If the
    block raises an Exception, logs "Error during:" at ERROR level with
    the traceback and re-raises the original exception instead of logging
    a successful completion. Uses the root logger and its configuration.

    Args:
        message (str): Description of the operation, such as
            "Calculate total".

    Yields:
        None: Runs the enclosed code block without providing an object
            for an optional `as` target.

    Raises:
        Exception: Re-raises any Exception raised by the enclosed block
            after logging it.

    Example:
        === "The Py_simple Way"
            ```python
            import logging
            from py_simple.easy_logging import log_step

            logging.basicConfig(level=logging.INFO)

            with log_step("Calculate total"):
                total = sum([10, 20, 30])

            print(total)  # -> 60
            ```

        === "The Traditional Way"
            ```python
            import logging

            logging.basicConfig(level=logging.INFO)

            try:
                logging.info("Starting: Calculate total")
                total = sum([10, 20, 30])
            except Exception:
                logging.exception("Error during: Calculate total")
                raise
            else:
                logging.info("Finished: Calculate total")

            print(total)  # -> 60
            ```
    """
    try:
        logging.info(f"Starting: {message}")
        yield
    except Exception:
        logging.exception(f"Error during: {message}")
        raise
    else:
        logging.info(f"Finished: {message}")


def log_function(
    message_template: str,
) -> Callable[[Callable[P, R]], Callable[P, R]]:
    """
    Creates a decorator that logs each call to a synchronous function and method.

    Formats the message using the function's argument names and values,
    including default values for omitted arguments. Excludes `self` and
    `cls` from the formatting context. Uses log_step to log the start,
    successful completion, or exception with a traceback through the
    root logger. Preserves the function's metadata and return value.

    Argument binding and message formatting happen before logging starts;
    errors in those steps propagate without being logged by this helper.
    For async functions or generators, this decorator only logs creation
    of the coroutine or generator, not its later execution.

    Args:
        message_template (str): Message with named str.format_map fields
            matching function parameters, such as "Add {a} and {b}".
            Format specifications such as "{price:.2f}" are supported.

    Returns:
        Callable[[Callable[P, R]], Callable[P, R]]: Decorator that wraps a
            function with logging while preserving its parameters and
            return type.

    Raises:
        KeyError: A message field is missing from the formatting context.
        ValueError: The message template or a format specification is
            invalid.
        TypeError: The supplied arguments cannot be bound to the wrapped
            function's signature.
        Exception: Re-raises any Exception from the wrapped function
            after logging it.

    Example:
        === "The Py_simple Way"
            ```python
            import logging
            from py_simple.easy_logging import log_function

            logging.basicConfig(level=logging.INFO)

            @log_function("Add {a} and {b}")
            def add(a: int, b: int = 10) -> int:
                return a + b

            print(add(5))  # -> 15; logs "Add 5 and 10"
            ```

        === "The Traditional Way"
            ```python
            import logging

            logging.basicConfig(level=logging.INFO)

            def add(a: int, b: int = 10) -> int:
                message = f"Add {a} and {b}"
                try:
                    logging.info(f"Starting: {message}")
                    result = a + b
                except Exception:
                    logging.exception(f"Error during: {message}")
                    raise
                else:
                    logging.info(f"Finished: {message}")
                    return result

            print(add(5))  # -> 15; logs "Add 5 and 10"
            ```
    """

    def decorator(func: Callable[P, R]) -> Callable[P, R]:
        func_signature = signature(func)

        @wraps(func)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            bound_args = func_signature.bind(*args, **kwargs)
            bound_args.apply_defaults()
            log_context = {
                name: value
                for name, value in bound_args.arguments.items()
                if name not in {"self", "cls"}
            }
            message = message_template.format_map(log_context)

            with log_step(message):
                return func(*args, **kwargs)

        return wrapper

    return decorator


def clear_log_file(file_path: str) -> bool:
    """
    Empties a log file, leaving it in place but with no contents.
    Args:
        file_path (str): Path to the log file to clear.
    Returns:
        bool: True if the file was cleared successfully, False if the
            file could not be found (e.g., False when the path doesn't exist).
    Example:
        === "The Py_simple Way"
            ```python
            from py_simple import clear_log_file
            clear_log_file("app.log")
            ```
        === "The Traditional Way"
            ```python
            import os
            if os.path.exists("app.log"):
                open("app.log", "w").close()
            ```
    """
    if not os.path.exists(file_path):
        return False

    with open(file_path, "w"):
        pass

    return True


def read_recent_log_lines(file_path: str, line_count: int = 10) -> list[str]:
    """
    Reads the most recent lines from a log file.

    Scans the file once, retaining only the requested number of recent lines
    instead of loading the entire log into memory.

    Args:
        file_path (str): Path to the log file to read.
        line_count (int, optional): Number of recent lines to return.
            Defaults to `10`.

    Returns:
        list[str]: The last `line_count` lines without trailing newline
            characters. Returns an empty list if the file does not exist
            or if `line_count` is less than `1`.

    Example:
        === "The Py_simple Way"
            ```python
            from py_simple import read_recent_log_lines

            recent_lines = read_recent_log_lines("app.log", line_count=5)
            ```

        === "The Traditional Way"
            ```python
            import os
            from collections import deque

            if os.path.exists("app.log"):
                with open("app.log") as log_file:
                    recent_lines = [
                        line.rstrip("\\n") for line in deque(log_file, maxlen=5)
                    ]
            else:
                recent_lines = []
            ```
    """
    if line_count < 1 or not os.path.exists(file_path):
        return []

    with open(file_path) as log_file:
        return [line.rstrip("\n") for line in deque(log_file, maxlen=line_count)]


def read_first_log_lines(file_path: str, line_count: int = 10) -> list[str]:
    """
    Reads the initial lines from a log file.

    Args:
        file_path (str): Path to the log file to read.
        line_count (int, optional): Number of initial lines to return.
            Defaults to `10`.

    Returns:
        list[str]: The first `line_count` lines without trailing newline
            characters. Returns an empty list if the file does not exist
            or if `line_count` is less than `1`.

    Example:
        === "The Py_simple Way"
            ```python
            from py_simple import read_first_log_lines

            initial_lines = read_first_log_lines("app.log", line_count=5)
            ```

        === "The Traditional Way"
            ```python
            import os

            if os.path.exists("app.log"):
                with open("app.log", encoding="utf-8") as log_file:
                    initial_lines = [
                        line.rstrip("\\n")
                        for _, line in zip(range(5), log_file)
                    ]
            else:
                initial_lines = []
            ```
    """
    if line_count < 1 or not os.path.exists(file_path):
        return []

    lines = []
    with open(file_path, encoding="utf-8") as log_file:
        for line in log_file:
            lines.append(line.rstrip("\n"))
            if len(lines) >= line_count:
                break
    return lines


def log_to_file(file_path: str, message: str) -> bool:
    """
    Appends a message to a log file.

    Creates the file if it does not exist and writes the message as one
    line. Returns True after the message is written successfully.

    Args:
        file_path (str): Path to the log file to write to.
        message (str): Message to append to the log file.

    Returns:
        bool: True when the message is written successfully.

    Example:
        === "The Py_simple Way"
            ```python
            from py_simple import log_to_file

            log_to_file("app.log", "Started import job")
            ```

        === "The Traditional Way"
            ```python
            with open("app.log", "a") as log_file:
                log_file.write("Started import job\\n")
            ```
    """
    with open(file_path, "a") as log_file:
        log_file.write(f"{message}\n")

    return True


def find_log_lines(file_path: str, search_text: str) -> list[str]:
    """
    Returns log file lines that contain the supplied search text.

    Searches case sensitively and removes trailing newline characters from
    returned lines. Returns an empty list when the file does not exist or
    when no lines contain the search text.

    Args:
        file_path (str): Path to the log file to search.
        search_text (str): Text to look for in each log line.

    Returns:
        list[str]: Matching log lines without trailing newline characters.

    Example:
        === "The Py_simple Way"
            ```python
            from py_simple.easy_logging import find_log_lines

            errors = find_log_lines("app.log", "ERROR")
            ```

        === "The Traditional Way"
            ```python
            import os

            if os.path.exists("app.log"):
                with open("app.log") as log_file:
                    errors = [
                        line.rstrip("\\n")
                        for line in log_file
                        if "ERROR" in line
                    ]
            else:
                errors = []
            ```
    """
    if not os.path.exists(file_path):
        return []

    with open(file_path) as log_file:
        return [line.rstrip("\n") for line in log_file if search_text in line]


def count_log_levels(file_path: str) -> dict[str, int]:
    """
    Counts how many lines in a log file mention each standard level.

    Looks for DEBUG, INFO, WARNING, ERROR, and CRITICAL as whole words,
    so a line is counted once for each level name it contains. A missing
    file returns zeros for every level.

    Args:
        file_path (str): Path to the log file to scan.

    Returns:
        dict[str, int]: Counts keyed by level name, always including
            DEBUG, INFO, WARNING, ERROR, and CRITICAL.

    Example:
        === "The Py_simple Way"
            ```python
            from py_simple import count_log_levels

            totals = count_log_levels("app.log")
            print(totals["ERROR"])
            ```

        === "The Traditional Way"
            ```python
            import os
            import re

            levels = ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
            totals = {level: 0 for level in levels}
            if os.path.exists("app.log"):
                with open("app.log") as log_file:
                    for line in log_file:
                        for level in levels:
                            if re.search(rf"\b{level}\b", line):
                                totals[level] += 1
            ```
    """
    levels = ("DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL")
    totals = {level: 0 for level in levels}
    if not os.path.exists(file_path):
        return totals

    patterns = {level: re.compile(rf"\b{level}\b") for level in levels}
    with open(file_path) as log_file:
        for line in log_file:
            for level, pattern in patterns.items():
                if pattern.search(line):
                    totals[level] += 1
    return totals


@contextmanager
def temporary_log_level(logger: logging.Logger, level: int | str) -> Iterator[None]:
    """
    Changes a logger's level for a block and restores its previous level.

    Restores the exact explicit level, including NOTSET, even if the block
    raises. Nested blocks restore the level that was active on entry.
    Handler levels/filters, logger filters, propagation and global logging
    settings still apply and are not changed. A shared logger's temporary
    level is visible to other users of that logger; this is not thread-local.

    Args:
        logger (logging.Logger): Logger to adjust, normally obtained with
            logging.getLogger(). Its explicit level will change.
        level (int | str): Integer logging level or a registered level name,
            such as logging.DEBUG or "debug". String names are uppercased,
            matching setup_file_logger. Integers follow Logger.setLevel.

    Yields:
        None: Runs the block without providing an `as` target value.

    Raises:
        TypeError: If logger is not a logging.Logger or level is neither
            an integer nor a string accepted by logging.
        ValueError: If a string does not name a registered logging level.
        BaseException: Propagates any exception from the enclosed block
            after restoring the previous level.

    Example:
        === "The Py_simple Way"
            ```python
            import logging
            from py_simple.easy_logging import temporary_log_level

            logger = logging.getLogger("example")
            logger.setLevel(logging.WARNING)
            with temporary_log_level(logger, "debug"):
                print(logger.isEnabledFor(logging.DEBUG))  # True
            print(logger.level == logging.WARNING)  # True
            ```

        === "The Traditional Way"
            ```python
            import logging

            logger = logging.getLogger("example")
            logger.setLevel(logging.WARNING)
            previous_level = logger.level
            logger.setLevel("DEBUG")
            try:
                print(logger.isEnabledFor(logging.DEBUG))  # True
            finally:
                logger.setLevel(previous_level)
            print(logger.level == logging.WARNING)  # True
            ```
    """
    if not isinstance(logger, logging.Logger):
        raise TypeError("logger must be a logging.Logger")
    if isinstance(level, str):
        level = level.upper()

    previous_level = logger.level
    logger.setLevel(level)
    try:
        yield
    finally:
        logger.setLevel(previous_level)


def setup_file_logger(
    log_file: str,
    level: int | str = logging.INFO,
    format_string: str = "%(asctime)s - %(levelname)s - %(message)s",
    name: str | None = None,
) -> logging.Logger:
    """
    Sets up and returns a logger configured to write to a file.

    Creates parent directories for the log file if they do not exist.
    Adds a `logging.FileHandler` formatted with `format_string` at the
    specified logging level. If a handler for the same file path is already
    attached to the logger, duplicate handlers are not added.

    Calling this again for the same logger and file updates both the
    handler level and format without adding another handler.

    Args:
        log_file (str): Path to the log file to write to.
        level (int or str, optional): Logging level such as `logging.INFO`,
            `logging.DEBUG`, or string equivalents like `"INFO"`.
            Defaults to `logging.INFO`.
        format_string (str, optional): Message format for the log handler.
            Defaults to `"%(asctime)s - %(levelname)s - %(message)s"`.
        name (str, optional): Name of the logger to configure. Defaults to
            `None`, which uses `log_file` as the logger name.

    Returns:
        logging.Logger: The configured logger instance.

    Example:
        === "The Py_simple Way"
            ```python
            from py_simple import setup_file_logger

            logger = setup_file_logger("app.log")
            logger.info("Application started")
            ```

        === "The Traditional Way"
            ```python
            import logging

            logger = logging.getLogger("app.log")
            logger.setLevel(logging.INFO)
            handler = logging.FileHandler("app.log", encoding="utf-8")
            handler.setLevel(logging.INFO)
            formatter = logging.Formatter(
                "%(asctime)s - %(levelname)s - %(message)s"
            )
            handler.setFormatter(formatter)
            logger.addHandler(handler)
            logger.info("Application started")
            ```
    """
    if isinstance(level, str):
        level = level.upper()

    logger_name = name if name is not None else log_file
    logger = logging.getLogger(logger_name)
    logger.setLevel(level)

    abs_path = os.path.abspath(log_file)
    handler_exists = False
    for handler in logger.handlers:
        if (
            isinstance(handler, logging.FileHandler)
            and os.path.abspath(getattr(handler, "baseFilename", "")) == abs_path
        ):
            handler.setLevel(level)
            handler.setFormatter(logging.Formatter(format_string))
            handler_exists = True

    if not handler_exists:
        parent_dir = os.path.dirname(abs_path)
        if parent_dir:
            os.makedirs(parent_dir, exist_ok=True)

        file_handler = logging.FileHandler(log_file, encoding="utf-8")
        file_handler.setLevel(level)
        file_handler.setFormatter(logging.Formatter(format_string))
        logger.addHandler(file_handler)

    return logger


def filter_log_lines(file_path: str, level: str) -> list[str]:
    """
    Returns the log lines matching the specified logging level.

    Args:
        file_path (str): Path to the log file to search.
        level (str): Logging level to filter by, such as "ERROR".

    Returns:
        list[str]: Matching log lines without trailing newline characters.
            Returns an empty list if no lines match the specified level.

    Raises:
        FileNotFoundError: If the specified log file does not exist.
        ValueError: If the specified logging level is invalid.

    Example:
        === "The Py_simple Way"
            ```python
            from py_simple.easy_logging import filter_log_lines

            errors = filter_log_lines("app.log", "ERROR")
            ```

        === "The Traditional Way"
            ```python
            errors = []
            level = "ERROR"

            with open("app.log", encoding="utf-8") as log_file:
                for line in log_file:
                    parts = line.split(" - ", 2)
                    if len(parts) >= 3 and parts[1] == level:
                        errors.append(line.rstrip("\\n"))
            ```
    """

    levels = ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
    level_content = []
    level = level.upper()

    if not os.path.exists(file_path):
        raise FileNotFoundError(f"File not found {file_path}")
    if level not in levels:
        raise ValueError(f"Invalid log level {level}")

    with open(file_path, encoding="utf-8") as log_file:
        for line in log_file:
            parts = line.split(" - ", 2)
            if len(parts) >= 3 and parts[1] == level:
                level_content.append(line.rstrip("\n"))
    return level_content
