from __future__ import annotations

from turboprint_logger.core.record import Record
from turboprint_logger.handlers.file import FileHandler

__all__ = ("SafeFileHandler",)


class SafeFileHandler(FileHandler):
    __slots__ = ()

    def emit(self, record: Record) -> None:
        super().emit(record)
        self.flush()

    @staticmethod
    def _schedule_flush() -> None:
        return None
