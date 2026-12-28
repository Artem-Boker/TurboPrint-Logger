# Менеджер статусов

`StatusManager` объединяет пять выключателей `StatusComponent`: `logger`, `handlers`,
`filters`, `global_handlers`, `global_filters`.

```python
from turboprint_logger.managers import StatusManager

status = StatusManager(handlers=False)
print(status.logger.enabled, status.handlers.enabled)

status.handlers.enable()
copy = status.copy()
status.handlers.disable()
print(copy.handlers.enabled, status.handlers.enabled)
```

Вывод:

```text
True False
True False
```

Что отключает каждый выключатель — см.
[статус логгера](../../loggers.md#статус-выключатели).
