from __future__ import annotations

from turboprint_logger.core.levels import Level, LevelType
from turboprint_logger.managers._mixins import ItemMixin

__all__ = ("LevelManager",)


class LevelManager(ItemMixin[LevelType]):
    default = Level.NOTSET

    def passed_level(self, item: LevelType) -> bool:
        # reading one reference is atomic, no lock needed
        return self._item.passed_level(  # pyright: ignore[reportAttributeAccessIssue]
            item
        )
