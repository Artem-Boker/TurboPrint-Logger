from __future__ import annotations

from .base import TurboPrintException

__all__ = (
    "ItemNotFoundError",
    "StateException",
    "TemporaryMixinError",
)


class StateException(TurboPrintException):
    """Base exception for logger state errors."""


class ItemNotFoundError(StateException):
    """The requested item does not exist."""


class TemporaryMixinError(StateException):
    """A temporary change cannot be applied or reverted."""
