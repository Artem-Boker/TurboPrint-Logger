from __future__ import annotations

from collections.abc import Callable, Iterator
from contextlib import contextmanager
from contextvars import ContextVar
from threading import Lock, RLock
from typing import Any

from turboprint_logger.exceptions.state import ItemNotFoundError, TemporaryMixinError
from turboprint_logger.exceptions.validation import InvalidNameException
from turboprint_logger.translate import t

__all__ = ("CollectionMixin", "ItemMixin", "MappingMixin", "TemporaryMixin")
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
    def temporary(  # ruff: ignore[missing-return-annotation-for-private-function, complex-structure]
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


class CollectionMixin[T](TemporaryMixin[T]):
    __slots__ = ("_base", "_lock", "_override")
    _items = _Overridable()

    def __init__(self, *items: T) -> None:
        self._lock = RLock()
        self._override = ContextVar("override", default=None)
        self._items = list(items)

    def get(self) -> tuple[T, ...]:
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


class ItemMixin[T](TemporaryMixin[T]):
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


class MappingMixin[V](TemporaryMixin[dict[str, V]]):
    __slots__ = ("_fallback", "_var")
    _normalize_key: Callable[[str], str]
    _normalize_value: Callable[[Any], V] = staticmethod(lambda value: value)

    def __init__(self, name: str, fallback: dict[str, V]) -> None:
        self._fallback = fallback
        self._var: ContextVar[dict[str, V]] = ContextVar(f"{name}_{id(self)}")

    def _data(self) -> dict[str, V]:
        return self._var.get(self._fallback)

    def _prepare(self, items: dict[str, Any]) -> dict[str, V]:
        return {
            self._normalize_key(key): self._normalize_value(value)
            for key, value in items.items()
        }

    def get(self) -> dict[str, V]:
        return dict(self._data())

    def clear(self) -> None:
        self._var.set(dict(self._fallback))

    def update(self, **items: V) -> None:
        self._var.set({**self._data(), **self._prepare(items)})

    def keys(self) -> list[str]:
        return list(self._data().keys())

    def values(self) -> list[V]:
        return list(self._data().values())

    def items(self) -> list[tuple[str, V]]:
        return list(self._data().items())

    @contextmanager
    def temporary(  # ruff: ignore[missing-return-annotation-for-private-function]
        self, *, replace: bool = False, **items: V
    ):
        new = self._prepare(items)
        token = self._var.set(new if replace else {**self._data(), **new})
        try:
            yield
        finally:
            self._var.reset(token)

    def copy(self) -> MappingMixin:
        return type(self)(**self._data())  # ty: ignore[invalid-argument-type]

    def __copy__(self) -> MappingMixin:
        return self.copy()

    def __len__(self) -> int:
        return len(self._data())

    def __bool__(self) -> bool:
        return True

    def __iter__(self) -> Iterator[tuple[str, V]]:
        return iter(self.items())

    def __contains__(self, key: str) -> bool:
        try:
            key = self._normalize_key(key)
        except InvalidNameException:
            return False
        return key in self._data()

    def __getitem__(self, key: str) -> V:
        return self._data()[self._normalize_key(key)]

    def __setitem__(self, key: str, value: V) -> None:
        self._var.set({
            **self._data(),
            self._normalize_key(key): self._normalize_value(value),
        })

    def __delitem__(self, key: str) -> None:
        key = self._normalize_key(key)
        current = self.get()
        if key not in current:
            raise ItemNotFoundError(t("managers.item_not_found", name=key))
        del current[key]
        self._var.set(current)

    def __str__(self) -> str:
        return self.__class__.__name__
