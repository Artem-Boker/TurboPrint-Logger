from __future__ import annotations

from .base import TurboPrintException

__all__ = (
    "ConfigException",
    "ConfigParserError",
    "ConfigSpecError",
)


class ConfigException(TurboPrintException):
    """Base exception for configuration errors."""


class ConfigParserError(ConfigException):
    """The configuration source cannot be read or parsed."""


class ConfigSpecError(ConfigException):
    """The configuration contains an invalid specification."""
