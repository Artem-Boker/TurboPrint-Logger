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
[статус логгера](../../loggers.md#%D1%81%D1%82%D0%B0%D1%82%D1%83%D1%81-%D0%B2%D1%8B%D0%BA%D0%BB%D1%8E%D1%87%D0%B0%D1%82%D0%B5%D0%BB%D0%B8).
