from __future__ import annotations

from .base import TurboPrintException

__all__ = (
    "ComponentException",
    "InterfaceMethodNotImplementedError",
    "InvalidFilterModeError",
    "InvalidRateLimitError",
    "SamplingRateError",
)


class ComponentException(TurboPrintException):
    """Base exception for pipeline component errors."""


class InterfaceMethodNotImplementedError(ComponentException):
    """A required interface method is not implemented."""


class InvalidFilterModeError(ComponentException):
    """The filter matching mode is unknown."""


class InvalidRateLimitError(ComponentException):
    """The rate limit parameters are invalid."""


class SamplingRateError(ComponentException):
    """The sampling rate is out of range."""
