# Шаблон: свой фильтр (`Filter`)

Нужен один метод: `filter(record)` возвращает `True`, чтобы пропустить запись.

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
log.filters.add(~MinLengthFilter(10))     # и не длиннее 9 символов

log.info("ок")
log.info("привет")
log.info("очень длинное сообщение")
```

Вывод:

```text
[дата время] app | INFO: привет
```

Фильтр вызывается для каждой записи — держите его быстрым. Ошибки обрабатывайте
внутри (см. [что бывает при сбое](../../filters.md#если-фильтр-упал)).
