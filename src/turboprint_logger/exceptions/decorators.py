from __future__ import annotations

from .base import TurboPrintException

__all__ = (
    "DecoratorException",
    "RetryDecoratorException",
    "RetryLimitExceededError",
    "UnknownRetryError",
)


class DecoratorException(TurboPrintException):
    """Base exception for decorator errors."""


class RetryDecoratorException(DecoratorException):
    """Base exception for the retry decorator."""


class RetryLimitExceededError(RetryDecoratorException):
    """All retry attempts have failed."""


class UnknownRetryError(RetryDecoratorException):
    """Retrying ended without a known cause."""
