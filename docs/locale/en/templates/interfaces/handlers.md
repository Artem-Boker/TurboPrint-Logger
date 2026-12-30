# Template: your own handler (`Handler`)

Needed when records must be sent where ready-made handlers cannot send them: to a
database, a messenger, over the network.

| Method | Required | What it does |
| ----- | :--------: | ---------- |
| `emit(record)` | yes | sends the record |
| `close()` | yes | releases resources |
| `flush()` | no | writes out the buffer; `log.flush()` calls it |
| `handle(record)` | provided | checks the level and filters, calls `emit` |

```python
from turboprint_logger import Level, get_logger
from turboprint_logger.interfaces import Handler


class ListHandler(Handler):
    def __init__(self, level=Level.NOTSET, formatter=None, filters=None):
        super().__init__(level, formatter, filters)
        self.lines = []

    def emit(self, record):
        formatter = self.formatter or record.logger.formatter.get()
        self.lines.append(formatter.format(record))

    def close(self):
        print("closed")


handler = ListHandler()
log = get_logger("app")
log.handlers.clear()
log.handlers.add(handler)
log.info("hello")
print(len(handler.lines))
log.shutdown()
```

Output:

```text
1
closed
```

* Calls may come from different threads — protect shared data with a lock.
* `close()` may be called repeatedly (including at program exit), make it safe
  for that.
