# Template: your own filter (`Filter`)

One method is needed: `filter(record)` returns `True` to let the record through.

```python
from turboprint_logger import get_logger
from turboprint_logger.interfaces import Filter


class MinLengthFilter(Filter):
    def __init__(self, size):
        self.size = size

    def filter(self, record):
        return len(record.message) >= self.size


log = get_logger("app")
log.filters.add(MinLengthFilter(3))
log.filters.add(~MinLengthFilter(10))     # and no longer than 9 characters

log.info("ok")
log.info("hello")
log.info("a very long message")
```

Output:

```text
[date time] app | INFO: hello
```

A filter is called for every record — keep it fast. Handle errors inside it (see
[what happens on failure](../../filters.md#if-a-filter-fails)).
