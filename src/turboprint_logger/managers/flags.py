from __future__ import annotations

from turboprint_logger.managers._mixins import MappingMixin
from turboprint_logger.utils.normalizers import normalize_flag_key

__all__ = ("FlagsManager",)


class FlagsManager(MappingMixin[bool]):
    __slots__ = ()
    _normalize_key = staticmethod(normalize_flag_key)
    _normalize_value = staticmethod(bool)

    def __init__(self, **flags: bool) -> None:
        super().__init__("turboprint_flags", {})
        self._fallback = self._prepare(flags)

    def is_enabled(self, name: str, default: bool | None = None) -> bool:  # ruff: ignore[boolean-annotated-positional-parameter]
        current = self._data()
        if name in current:
            return current[name]
        return self._fallback.get(name, False) if default is None else bool(default)

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(flags={self.keys()})"
