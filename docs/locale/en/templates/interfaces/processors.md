# Template: your own processor (`Processor`)

Both methods are optional: `start(record)` returns the record (it can be changed
here), `end(record)` receives it read-only.

```python
from turboprint_logger import get_logger
from turboprint_logger.interfaces import Processor


class NumberProcessor(Processor):
    def __init__(self):
        self.count = 0

    def start(self, record):
        self.count += 1
        record.message = f"#{self.count} {record.message}"
        return record

    def end(self, record):
        print("processed:", record.message)


log = get_logger("app")
log.processors.add(NumberProcessor())
log.info("hello")
```

Output:

```text
[date time] app | INFO: #1 hello
processed: #1 hello
```
