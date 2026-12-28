from __future__ import annotations

from .base import TurboPrintException

__all__ = (
    "InvalidContainerNameError",
    "InvalidContextKeyError",
    "InvalidFlagKeyError",
    "InvalidLevelNameError",
    "InvalidLoggerNameError",
    "InvalidNameException",
    "TranslationException",
    "TranslationKeyError",
    "UnsupportedLanguageError",
    "ValidationException",
)


class ValidationException(TurboPrintException):
    """Base exception for validation errors."""


class InvalidNameException(ValidationException):
    """Base exception for invalid names and keys."""


class InvalidContainerNameError(InvalidNameException):
    """The container name is invalid or reserved."""


class InvalidContextKeyError(InvalidNameException):
    """The context key is invalid or reserved."""


class InvalidFlagKeyError(InvalidNameException):
    """The flag key is invalid or reserved."""


class InvalidLevelNameError(InvalidNameException):
    """The level name is invalid or reserved."""


class InvalidLoggerNameError(InvalidNameException):
    """The logger name is invalid or reserved."""


class TranslationException(ValidationException):
    """Base exception for translation errors."""


class UnsupportedLanguageError(TranslationException):
    """The language is not supported."""


class TranslationKeyError(TranslationException):
    """The translation key cannot be resolved."""
