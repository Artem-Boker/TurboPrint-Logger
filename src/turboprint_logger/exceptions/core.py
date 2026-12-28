from __future__ import annotations

from .base import TurboPrintException

__all__ = (
    "ContainerAlreadyExistsError",
    "ContainerException",
    "ContainerInstantiationError",
    "CoreException",
    "InvalidLevelColorError",
    "InvalidLevelEmojiError",
    "InvalidLevelError",
    "InvalidLevelTypeError",
    "LevelException",
    "LevelNameAlreadyExistsError",
    "LevelValueAlreadyExistsError",
    "LoggerAlreadyExistsError",
    "LoggerException",
    "LoggerInstantiationError",
    "NegativeLevelError",
    "PluginAlreadyRegisteredError",
    "PluginException",
    "PluginNotFoundError",
    "PluginTypeError",
    "RecordMutationError",
)


class CoreException(TurboPrintException):
    """Base exception for core errors."""


class ContainerException(CoreException):
    """Base exception for container errors."""


class ContainerInstantiationError(ContainerException):
    """A container was instantiated directly."""


class ContainerAlreadyExistsError(ContainerException):
    """A container with this name already exists."""


class LoggerException(CoreException):
    """Base exception for logger errors."""


class LoggerInstantiationError(LoggerException):
    """A logger was instantiated directly."""


class LoggerAlreadyExistsError(LoggerException):
    """A logger with this name already exists."""


class RecordMutationError(CoreException):
    """An attempt was made to change a read-only record."""


class LevelException(CoreException):
    """Base exception for level errors."""


class InvalidLevelError(LevelException):
    """The level is unknown."""


class NegativeLevelError(LevelException):
    """The level value is negative."""


class InvalidLevelColorError(LevelException):
    """The level color is invalid."""


class InvalidLevelEmojiError(LevelException):
    """The level emoji alias is invalid."""


class LevelNameAlreadyExistsError(LevelException):
    """A level with this name already exists."""


class LevelValueAlreadyExistsError(LevelException):
    """A level with this value already exists."""


class InvalidLevelTypeError(LevelException):
    """The level has an unsupported type."""


class PluginException(CoreException):
    """Base exception for plugin errors."""


class PluginNotFoundError(PluginException):
    """No plugin is registered under this name."""


class PluginTypeError(PluginException):
    """The plugin does not implement the required interface."""


class PluginAlreadyRegisteredError(PluginException):
    """The plugin name is already taken."""
