from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Callable, Iterable

from turboprint_logger.core.record import Record
from turboprint_logger.exceptions.components import InterfaceMethodNotImplementedError
from turboprint_logger.translate import t

__all__ = ("Filter",)


class Filter(ABC):
    __slots__ = ()

    @abstractmethod
    def filter(self, record: Record) -> bool:
        msg = t("interfaces.not_implemented", method="Filter.filter")
        raise InterfaceMethodNotImplementedError(msg)

    def __invert__(self) -> Filter:
        if isinstance(self, _NegatedFilter):
            return self._inner
        return _NegatedFilter(self)

    def __and__(self, other: object) -> Filter:
        if not isinstance(other, Filter):
            return NotImplemented
        return _CombinedFilter(all, self, other)

    def __or__(self, other: object) -> Filter:
        if not isinstance(other, Filter):
            return NotImplemented
        return _CombinedFilter(any, self, other)

    def __str__(self) -> str:
        return self.__class__.__name__

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}()"


class _NegatedFilter(Filter):
    __slots__ = ("_inner",)

    def __init__(self, inner: Filter) -> None:
        self._inner = inner

    def filter(self, record: Record) -> bool:
        return not self._inner.filter(record)

    def __invert__(self) -> Filter:
        return self._inner

    def __str__(self) -> str:
        return f"~{self._inner}"

    def __repr__(self) -> str:
        return f"~{self._inner!r}"


class _CombinedFilter(Filter):
    __slots__ = ("_check", "_symbol", "filters")

    def __init__(
        self, check: Callable[[Iterable[bool]], bool], *filters: Filter
    ) -> None:
        self._check = check
        self._symbol = " & " if self._check is all else " | "
        self.filters = filters

    def filter(self, record: Record) -> bool:
        return self._check(f.filter(record) for f in self.filters)

    def __str__(self) -> str:
        return self._symbol.join(str(f) for f in self.filters)

    def __repr__(self) -> str:
        return self._symbol.join(repr(f) for f in self.filters)
