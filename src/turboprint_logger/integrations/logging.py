from __future__ import annotations

import logging
import re
from bisect import bisect_right

from turboprint_logger.core.container import Container
from turboprint_logger.core.levels import Level, LevelType
from turboprint_logger.exceptions.validation import InvalidLoggerNameError

__all__ = ("LoggingAdapter", "install_adapter", "logging_container")

_STD_TO_CUSTOM_LEVEL = {
    logging.NOTSET: Level.NOTSET,
    logging.DEBUG: Level.DEBUG,
    logging.INFO: Level.INFO,
    logging.WARN: Level.WARNING,
    logging.WARNING: Level.WARNING,
    logging.ERROR: Level.ERROR,
    logging.FATAL: Level.CRITICAL,
    logging.CRITICAL: Level.CRITICAL,
}
_SORTED_LEVELS = sorted(_STD_TO_CUSTOM_LEVEL)
logging_container = Container._create("logging")


class LoggingAdapter(logging.Handler):
    def __init__(self, level: int = logging.NOTSET) -> None:
        super().__init__(level)

    def emit(self, record: logging.LogRecord) -> None:
        try:
            try:
                logger = logging_container.get_logger(record.name)
            except InvalidLoggerNameError:
                logger = logging_container.get_logger(self._safe_name(record.name))
            logger.metrics.add(self._get_level(record.levelno))
        except Exception:  # ruff: ignore[catch-exception-or-base-exception]
            self.handleError(record)

    @staticmethod
    def _safe_name(name: str) -> str:
        parts = (
            re.sub(r"[^a-z0-9]+", "_", p).strip("_") for p in name.lower().split(".")
        )
        return ".".join(filter(None, parts)) or "root"

    @staticmethod
    def _get_level(level: int) -> LevelType:
        index = bisect_right(_SORTED_LEVELS, level) - 1
        if index < 0:
            return Level.NOTSET
        return _STD_TO_CUSTOM_LEVEL[_SORTED_LEVELS[index]]


def install_adapter(level: int = logging.NOTSET) -> LoggingAdapter:
    handler = LoggingAdapter(level)
    logging.root.addHandler(handler)
    return handler
