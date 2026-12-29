from __future__ import annotations

from collections import OrderedDict
from collections.abc import Callable
from threading import Lock

from turboprint_logger.core.record import Record
from turboprint_logger.interfaces import Filter
from turboprint_logger.utils.record import RECORD_FIELDS, get_string_record_field

__all__ = ("CooldownFilter",)


class CooldownFilter(Filter):
    __slots__ = ("_lock", "cooldown", "cooldown_keys", "field", "last_cooldown")

    def __init__(
        self,
        cooldown: float,
        *,
        key: RECORD_FIELDS | str | Callable[[Record], str] | None = None,
    ) -> None:
        self.cooldown = cooldown
        self.field = key
        self.cooldown_keys: OrderedDict[str, float] = OrderedDict()
        self.last_cooldown = 0.0
        self._lock = Lock()

    def filter(self, record: Record) -> bool:
        now = record.date_time.timestamp()
        if self.field is None:
            with self._lock:
                if self.last_cooldown + self.cooldown > now:
                    return False
                self.last_cooldown = now
                return True

        if isinstance(self.field, Callable):
            key = self.field(record)
        else:
            key = get_string_record_field(record, self.field)

        with self._lock:
            keys = self.cooldown_keys
            while keys and next(iter(keys.values())) + self.cooldown <= now:
                keys.popitem(last=False)
            if key in keys and keys[key] + self.cooldown > now:
                return False
            keys[key] = now
            keys.move_to_end(key)
            self.last_cooldown = now
            return True
