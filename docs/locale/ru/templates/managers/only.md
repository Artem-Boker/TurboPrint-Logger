# Менеджеры значений и словарей

| Менеджер | Хранит | Изменение |
| -------- | ------ | --------- |
| `LevelManager` | уровень | `set` |
| `FormatterManager` | форматтер | `set` |
| `ContextManager` | словарь | `update` |
| `FlagsManager` | словарь «да/нет» | `update` |
| `MetricsManager` | счётчики | `add`, `subtract`, `reset` |

`GlobalManager` и `DefaultManager` — наборы этих менеджеров: это
`container.globals` и `container.defaults`.

```python
from turboprint_logger import Level
from turboprint_logger.managers import (
    ContextManager,
    DefaultManager,
    FlagsManager,
    FormatterManager,
    GlobalManager,
    LevelManager,
    MetricsManager,
)

level = LevelManager(Level.ERROR)
print(level.get().name)
print(type(FormatterManager().get()).__name__)

context = ContextManager(a=1)
flags = FlagsManager(on=True)
print(context.copy().get(), flags.copy().get())

metrics = MetricsManager()
metrics.add(Level.INFO)
print(metrics.copy().total())

print(GlobalManager().propagate, DefaultManager().level.get().name)
```

Вывод:

```text
ERROR
SimpleFormatter
{'a': 1} {'on': True}
1
True NOTSET
```
