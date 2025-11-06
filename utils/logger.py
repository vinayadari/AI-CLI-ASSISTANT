"""Logging utility for the application."""
import logging
import sys
from pathlib import Path

from config import LOG_LEVEL, LOG_FORMAT, LOG_FILE


class ConsoleFilter(logging.Filter):
    """Filter to suppress INFO and DEBUG from console."""

    def filter(self, record):
        return record.levelno >= logging.WARNING


def setup_logger(name: str) -> logging.Logger:
    """
    Set up a logger with file and console handlers.

    Args:
        name: Logger name (typically __name__)

    Returns:
        Configured logger instance
    """
    logger = logging.getLogger(name)

    if logger.handlers:
        return logger

    logger.setLevel(LOG_LEVEL)

    formatter = logging.Formatter(LOG_FORMAT)

    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.WARNING)
    console_handler.setFormatter(formatter)
    console_handler.addFilter(ConsoleFilter())

    try:
        LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
        file_handler = logging.FileHandler(LOG_FILE, encoding='utf-8')
        file_handler.setLevel(logging.DEBUG)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
    except Exception as e:
        print(f"Warning: Could not create file handler: {e}")

    logger.addHandler(console_handler)

    return logger
