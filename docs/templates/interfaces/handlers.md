# Шаблон: свой обработчик (`Handler`)

Нужен, когда записи надо отправить туда, куда готовые обработчики не умеют: в базу,
мессенджер, по сети.

| Метод | Обязателен | Что делает |
| ----- | :--------: | ---------- |
| `emit(record)` | да | отправляет запись |
| `close()` | да | освобождает ресурсы |
| `flush()` | нет | дописывает буфер; его вызовет `log.flush()` |
| `handle(record)` | уже есть | проверяет уровень и фильтры, вызывает `emit` |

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
        print("закрыт")


handler = ListHandler()
log = get_logger("app")
log.handlers.clear()
log.handlers.add(handler)
log.info("привет")
print(len(handler.lines))
log.shutdown()
```

Вывод:

```text
1
закрыт
```

- Вызовы могут идти из разных потоков — защищайте общие данные блокировкой.
- `close()` может вызываться повторно (в том числе при завершении программы), сделайте
  его безопасным для этого.
