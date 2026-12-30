# Value and dictionary managers

| Manager | Stores | Changed with |
| -------- | ------ | --------- |
| `LevelManager` | level | `set` |
| `FormatterManager` | formatter | `set` |
| `ContextManager` | dict | `update` |
| `FlagsManager` | yes/no dict | `update` |
| `MetricsManager` | counters | `add`, `subtract`, `reset` |

`GlobalManager` and `DefaultManager` are sets of these managers: they are
`container.globals` and `container.defaults`.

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

Output:

```text
ERROR
SimpleFormatter
{'a': 1} {'on': True}
1
True NOTSET
```
