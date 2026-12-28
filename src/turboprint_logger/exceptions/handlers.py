from __future__ import annotations

from .base import TurboPrintException

__all__ = (
    "FileClosedError",
    "FileHandlerConfigException",
    "FileHandlerException",
    "FileOpenError",
    "FileWriteError",
    "HandlerCloseError",
    "HandlerException",
    "InvalidBufferSizeError",
    "InvalidFlushIntervalError",
    "InvalidRotationLimitError",
    "InvalidSeparatorError",
    "InvalidStreamError",
    "InvalidStreamFlushIntervalError",
    "InvalidWhenError",
    "RotationLimitRequiredError",
    "StreamHandlerException",
)


class HandlerException(TurboPrintException):
    """Base exception for handler errors."""


class HandlerCloseError(HandlerException):
    """The handler could not be closed cleanly."""


class StreamHandlerException(HandlerException):
    """Base exception for stream handler errors."""


class InvalidStreamError(StreamHandlerException):
    """The object cannot be used as an output stream."""


class InvalidBufferSizeError(StreamHandlerException):
    """The buffer size is invalid."""


class InvalidStreamFlushIntervalError(StreamHandlerException):
    """The stream flush interval is invalid."""


class FileHandlerException(HandlerException):
    """Base exception for file handler errors."""


class FileOpenError(FileHandlerException):
    """The log file cannot be opened."""


class FileWriteError(FileHandlerException):
    """Writing to the log file failed."""


class FileClosedError(FileHandlerException):
    """The log file is already closed."""


class FileHandlerConfigException(FileHandlerException):
    """Base exception for file handler settings."""


class InvalidSeparatorError(FileHandlerConfigException):
    """The record separator is invalid."""


class InvalidFlushIntervalError(FileHandlerConfigException):
    """The file flush interval is invalid."""


class InvalidWhenError(FileHandlerConfigException):
    """The rotation period is not supported."""


class RotationLimitRequiredError(FileHandlerConfigException):
    """No rotation limit was specified."""


class InvalidRotationLimitError(FileHandlerConfigException):
    """A rotation limit or backup count would damage the log."""
