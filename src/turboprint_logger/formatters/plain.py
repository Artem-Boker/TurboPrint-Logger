from __future__ import annotations

from typing import override

from turboprint_logger.core.record import Record
from turboprint_logger.interfaces import Formatter
from turboprint_logger.utils.traceback import with_traceback

__all__ = ("PlainFormatter",)


class PlainFormatter(Formatter):
    __slots__ = ("show_traceback",)

    def __init__(self, *, show_traceback: bool = True) -> None:
        self.show_traceback = show_traceback

    @override
    def format(self, record: Record) -> str:
        if self.show_traceback:
            return with_traceback(record, record.message)
        return record.message
