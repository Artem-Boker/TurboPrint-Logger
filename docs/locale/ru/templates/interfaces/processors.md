# Шаблон: свой процессор (`Processor`)

Оба метода необязательны: `start(record)` возвращает запись (здесь её можно менять),
`end(record)` получает её только для чтения.

```python
from turboprint_logger import get_logger
from turboprint_logger.interfaces import Processor


class NumberProcessor(Processor):
    def __init__(self):
        self.count = 0

    def start(self, record):
        self.count += 1
        record.message = f"№{self.count} {record.message}"
        return record

    def end(self, record):
        print("обработано:", record.message)


log = get_logger("app")
log.processors.add(NumberProcessor())
log.info("привет")
```

Вывод:

```text
[дата время] app | INFO: №1 привет
обработано: №1 привет
```
