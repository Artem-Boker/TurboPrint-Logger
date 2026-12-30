# Шаблон: свой форматтер (`Formatter`)

Нужен один метод: `format(record)` возвращает строку.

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
log.handlers.add(StreamHandler(formatter=PrefixFormatter("[мой]")))
log.info("привет")
```

Вывод:

```text
[мой] INFO привет
```

Один форматтер могут вызывать разные потоки — не храните в нём изменяемое состояние.
