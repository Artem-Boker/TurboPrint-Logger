from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager
from contextvars import ContextVar
from threading import Lock, RLock
from typing import TypeVar

from turboprint_logger.exceptions.managers import TemporaryMixinError
from turboprint_logger.translate import t
from turboprint_logger.utils.normalizers import normalize_context_key

__all__ = ("CollectionMixin", "ItemMixin", "TemporaryMixin")
T = TypeVar("T")
_MISSING = object()


class _Overridable:
    def __get__(self, obj, owner=None):  # ruff: ignore[unannotated-parameter, missing-return-annotation-for-special-method]
        if obj is None:
            return self
        box = obj._override.get()
        return box[0] if box else obj._base

    def __set__(self, obj, value) -> None:  # ruff: ignore[unannotated-parameter]
        if box := obj._override.get():
            box[0] = value
        else:
            obj._base = value


class TemporaryMixin[T]:
    _lock: Lock | RLock
    _override: ContextVar

    @contextmanager
    def temporary(  # ruff: ignore[missing-return-annotation-for-private-function, complex-structure, too-many-branches]
        self,
        *args,
        replace: bool = True,
        **kwargs,
    ):
        with self._lock:
            if hasattr(self, "_enabled"):
                if args:
                    msg = t("managers.status_keywords_only")
                    raise TemporaryMixinError(msg)
                if unknown := set(kwargs) - {"status"}:
                    names = ", ".join(sorted(unknown))
                    msg = t("managers.unexpected_keywords", names=names)
                    raise TemporaryMixinError(msg)
                status = kwargs.pop("status", True)
                value = status
            elif hasattr(self, "_item"):
                item = kwargs.pop("item", _MISSING)
                if item is not _MISSING and args:
                    msg = t("managers.item_either")
                    raise TemporaryMixinError(msg)
                if item is _MISSING:
                    if len(args) != 1:
                        msg = t("managers.item_exactly_one")
                        raise TemporaryMixinError(msg)
                    item = args[0]
                if kwargs:
                    msg = t("managers.item_only")
                    raise TemporaryMixinError(msg)
                value = item
            elif hasattr(self, "_items") and isinstance(self._items, list):
                if kwargs:
                    msg = t("managers.collection_positional_only")
                    raise TemporaryMixinError(msg)
                value = list(args) if replace else [*self._items, *args]
            elif hasattr(self, "_items") and isinstance(self._items, dict):
                items = kwargs
                if args:
                    msg = t("managers.context_keywords_only")
                    raise TemporaryMixinError(msg)
                normalized = {
                    normalize_context_key(key): value for key, value in items.items()
                }
                value = normalized if replace else {**self._items, **normalized}
            else:
                msg = t(
                    "managers.temporary_unsupported", class_name=self.__class__.__name__
                )
                raise TemporaryMixinError(msg)
        token = self._override.set([value])
        try:
            yield
        finally:
            self._override.reset(token)


class CollectionMixin(TemporaryMixin[T]):
    __slots__ = ("_base", "_lock", "_override")
    _items = _Overridable()

    def __init__(self, *items: T) -> None:
        self._lock = RLock()
        self._override = ContextVar("override", default=None)
        self._items = list(items)

    def get(self) -> tuple[T, ...]:
        with self._lock:
            return tuple(self._items)

    def add(self, *items: T) -> None:
        with self._lock:
            self._items.extend(items)

    def remove(self, item: T) -> bool:
        try:
            with self._lock:
                self._items.remove(item)
        except ValueError:
            return False
        return True

    def clear(self) -> None:
        with self._lock:
            self._items.clear()

    def copy(self) -> CollectionMixin[T]:
        with self._lock:
            return CollectionMixin(*self._items)

    def __copy__(self) -> CollectionMixin[T]:
        return self.copy()

    def __len__(self) -> int:
        with self._lock:
            return len(self._items)

    def __iter__(self) -> Iterator[T]:
        with self._lock:
            return iter(self._items.copy())

    def __getitem__(self, index: int) -> T:
        with self._lock:
            return list(self._items)[index]

    def __contains__(self, item: T) -> bool:
        with self._lock:
            return item in self._items

    def __reversed__(self) -> Iterator[T]:
        with self._lock:
            return iter(self._items[::-1])

    def __bool__(self) -> bool:
        with self._lock:
            return bool(self._items)

    def __str__(self) -> str:
        return f"{self.__class__.__name__}(count={len(self._items)})"

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(items={self._items!r})"


class ItemMixin(TemporaryMixin[T]):
    __slots__ = ("_base", "_lock", "_override")
    _item = _Overridable()
    default: T

    def __init__(self, item: T | None = None) -> None:
        self._lock = RLock()
        self._override = ContextVar("override", default=None)
        self._item = item if item is not None else self.default

    def get(self) -> T:
        with self._lock:
            return self._item  # pyright: ignore[reportReturnType]

    def set(self, item: T) -> None:
        with self._lock:
            self._item = item

    def copy(self) -> ItemMixin[T]:
        with self._lock:
            return ItemMixin(self._item)

    def __copy__(self) -> ItemMixin[T]:
        return self.copy()

    def __str__(self) -> str:
        return f"{self.__class__.__name__}(item={self._item!s})"

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(item={self._item!r})"
