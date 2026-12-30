# Status manager

`StatusManager` combines five `StatusComponent` switches: `logger`, `handlers`,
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

Output:

```text
True False
True False
```

For what each switch turns off, see
[logger status](../../loggers.md#status-switches).
