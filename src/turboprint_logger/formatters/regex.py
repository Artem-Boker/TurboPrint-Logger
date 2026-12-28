from __future__ import annotations

from re import Pattern
from re import compile as re_compile

from turboprint_logger.core.record import Record
from turboprint_logger.interfaces import Formatter
from turboprint_logger.utils.traceback import with_traceback

__all__ = ("RegexFormatter",)


class RegexFormatter(Formatter):
    __slots__ = ("pattern", "replacement", "show_traceback")

    def __init__(
        self,
        pattern: str | Pattern[str],
        replacement: str = "",
        flags: int = 0,
        *,
        show_traceback: bool = True,
    ) -> None:
        self.show_traceback = show_traceback
        if isinstance(pattern, str):
            self.pattern = re_compile(pattern, flags)
        else:
            self.pattern = pattern
        self.replacement = replacement

    def format(self, record: Record) -> str:
        text = record.message
        if self.show_traceback:
            text = with_traceback(record, text)
        return self.pattern.sub(self.replacement, text)
