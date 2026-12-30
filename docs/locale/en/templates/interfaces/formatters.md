# Template: your own formatter (`Formatter`)

One method is needed: `format(record)` returns a string.

```python
from turboprint_logger import get_logger
from turboprint_logger.handlers import StreamHandler
from turboprint_logger.interfaces import Formatter


class PrefixFormatter(Formatter):
    def __init__(self, prefix):
        self.prefix = prefix

    def format(self, record):
        return f"{self.prefix} {record.level.name} {record.message}"


log = get_logger("app")
log.handlers.clear()
log.handlers.add(StreamHandler(formatter=PrefixFormatter("[mine]")))
log.info("hello")
```

Output:

```text
[mine] INFO hello
```

One formatter can be called by different threads — do not keep mutable state in
it.
