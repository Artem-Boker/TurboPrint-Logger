from __future__ import annotations

from re import IGNORECASE
from re import compile as re_compile
from typing import Literal, get_args

from turboprint_logger.core.record import Record
from turboprint_logger.exceptions.components import InvalidFilterModeError
from turboprint_logger.interfaces import Filter
from turboprint_logger.translate import t

__all__ = ("NameFilter",)

_MODES = Literal["exact", "startswith", "endswith", "contains", "regex"]


class NameFilter(Filter):
    __slots__ = ("ignorecase", "mode", "pattern")

    def __init__(self, pattern: str, mode: _MODES, *, ignorecase: bool = True) -> None:
        if mode.lower() not in get_args(_MODES):
            msg = t("filters.invalid_mode", mode=mode.lower())
            raise InvalidFilterModeError(msg)

        self.mode = mode.strip().lower()
        self.ignorecase = ignorecase
        self.pattern = (
            pattern.lower() if ignorecase and self.mode != "regex" else pattern
        )
        if self.mode == "regex":
            re_compile(self.pattern)

    def filter(self, record: Record) -> bool:
        name = record.logger.name
        name = name.lower() if self.ignorecase else name

        if self.mode == "startswith":
            return name.startswith(self.pattern)
        if self.mode == "endswith":
            return name.endswith(self.pattern)
        if self.mode == "contains":
            return self.pattern in name
        if self.mode == "regex":
            flags = IGNORECASE if self.ignorecase else 0
            return bool(re_compile(self.pattern, flags).search(name))
        return name == self.pattern if self.mode == "exact" else False
