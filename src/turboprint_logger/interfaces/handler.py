from __future__ import annotations

from abc import ABC, abstractmethod
from atexit import register
from contextlib import suppress
from weakref import WeakSet

from turboprint_logger.core.levels import Level, LevelType
from turboprint_logger.core.record import Record
from turboprint_logger.exceptions.components import InterfaceMethodNotImplementedError
from turboprint_logger.interfaces import Filter, Formatter
from turboprint_logger.translate import t

__all__ = ("Handler",)

_LIVE_HANDLERS: WeakSet[Handler] = WeakSet()


@register
def _close_live_handlers() -> None:
    for handler in list(_LIVE_HANDLERS):
        with suppress(Exception):
            handler.close()


class Handler(ABC):
    __slots__ = ("__weakref__", "filters", "formatter", "level")

    def __init__(
        self,
        level: LevelType = Level.NOTSET,
        formatter: Formatter | None = None,
        filters: list[Filter] | None = None,
    ) -> None:
        self.level = level
        self.formatter = formatter
        self.filters = filters or []
        _LIVE_HANDLERS.add(self)

    def handle(self, record: Record) -> None:
        if record.level.value >= self.level.value and all(
            f.filter(record) for f in self.filters
        ):
            self.emit(record)

    @abstractmethod
    def emit(self, record: Record) -> None:
        msg = t("interfaces.not_implemented", method="Handler.emit")
        raise InterfaceMethodNotImplementedError(msg)

    @abstractmethod
    def close(self) -> None:
        msg = t("interfaces.not_implemented", method="Handler.close")
        raise InterfaceMethodNotImplementedError(msg)

    def __str__(self) -> str:
        return self.__class__.__name__

    def __repr__(self) -> str:
        return (
            f"{self.__class__.__name__}("
            f"level={self.level}, "
            f"formatter={self.formatter}, "
            f"filters={tuple(self.filters)})"
        )
