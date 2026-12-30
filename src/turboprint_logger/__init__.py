from __future__ import annotations

from contextlib import suppress

from colorama import just_fix_windows_console

from . import decorators, filters, formatters, handlers, processors
from .core import (
    Config,
    Container,
    Level,
    LevelType,
    Logger,
    Record,
    get_default_container,
    plugins,
)
from .exceptions.core import PluginAlreadyRegisteredError
from .integrations.logging import LoggingAdapter, install_adapter
from .managers import ConfigManager, LocaleManager
from .utils.context import in_current_context

get_logger = Logger.get_logger  # ruff: ignore[non-empty-init-module]
get_container = Container.get_container  # ruff: ignore[non-empty-init-module]

__all__ = (
    "Config",
    "ConfigManager",
    "Container",
    "Level",
    "LevelType",
    "LocaleManager",
    "Logger",
    "LoggingAdapter",
    "Record",
    "decorators",
    "filters",
    "formatters",
    "get_container",
    "get_default_container",
    "get_logger",
    "handlers",
    "in_current_context",
    "install_adapter",
    "processors",
)

__version__ = "0.5.2"


def __register_from_package(package, registry_func) -> None:  # ruff: ignore[non-empty-init-module, unannotated-parameter]
    if not hasattr(package, "__all__"):
        return
    for name in package.__all__:
        cls = getattr(package, name)
        if not isinstance(cls, type):
            continue
        with suppress(PluginAlreadyRegisteredError):
            registry_func(name)(cls)


just_fix_windows_console()  # ruff: ignore[non-empty-init-module]
__register_from_package(filters, plugins.register_filter)  # ruff: ignore[non-empty-init-module]
__register_from_package(formatters, plugins.register_formatter)  # ruff: ignore[non-empty-init-module]
__register_from_package(handlers, plugins.register_handler)  # ruff: ignore[non-empty-init-module]
__register_from_package(processors, plugins.register_processor)  # ruff: ignore[non-empty-init-module]
