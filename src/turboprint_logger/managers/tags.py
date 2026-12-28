from __future__ import annotations

from turboprint_logger.managers._mixins import CollectionMixin

__all__ = ("TagsManager",)


class TagsManager(CollectionMixin[str]):
    def __init__(self, *items: str) -> None:
        super().__init__(*dict.fromkeys(items))

    def add(self, *items: str) -> None:
        with self._lock:
            self._items.extend(
                tag for tag in dict.fromkeys(items) if tag not in self._items
            )

    def get(self) -> set[str]:  # pyright: ignore[reportIncompatibleMethodOverride] # ty:ignore[incompatible-method-override]
        with self._lock:
            return set(self._items.copy())
