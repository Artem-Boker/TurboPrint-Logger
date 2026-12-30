from __future__ import annotations

from threading import Lock
from time import time

from turboprint_logger.core.record import Record
from turboprint_logger.exceptions.components import InvalidRateLimitError
from turboprint_logger.interfaces import Filter
from turboprint_logger.translate import t
from turboprint_logger.utils.record import get_string_record_field

__all__ = ("RateLimitFilter",)


class RateLimitFilter(Filter):
    __slots__ = (
        "_buckets",
        "_evict_after",
        "_lock",
        "_next_sweep",
        "capacity",
        "key",
        "per",
        "rate",
    )

    def __init__(
        self,
        rate: float,
        per: float = 1.0,
        burst: float | None = None,
        key: str | None = None,
    ) -> None:
        if rate <= 0:
            msg = t("common.must_be_positive", name="rate")
            raise InvalidRateLimitError(msg)
        if per <= 0:
            msg = t("common.must_be_positive", name="per")
            raise InvalidRateLimitError(msg)
        self.rate = rate
        self.per = per
        capacity = burst if burst is not None and burst > 0 else rate
        self.capacity = max(1.0, capacity)
        self.key = key
        self._buckets: dict[str, tuple[float, float]] = {}
        self._lock = Lock()
        self._evict_after = self.capacity / self.rate * self.per * 2
        self._next_sweep = 0.0

    def filter(self, record: Record) -> bool:
        key = get_string_record_field(record, self.key) if self.key else "__default__"
        now = time()
        with self._lock:
            if now >= self._next_sweep:
                self._next_sweep = now + self._evict_after
                for k, (_, ts) in list(self._buckets.items()):
                    if now - ts > self._evict_after:
                        del self._buckets[k]
            if key not in self._buckets:
                if self.capacity >= 1.0:
                    self._buckets[key] = (self.capacity - 1.0, now)
                    return True
                return False

            tokens, last_ts = self._buckets[key]

            if self.per > 0:
                elapsed = now - last_ts
                refill = elapsed * (self.rate / self.per)
                tokens = min(self.capacity, tokens + refill)

            if tokens >= 1.0:
                self._buckets[key] = (tokens - 1.0, now)
                return True

            self._buckets[key] = (tokens, now)

            return False
