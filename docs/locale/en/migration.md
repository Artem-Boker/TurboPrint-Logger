# Migrating from the standard `logging`

## Equivalents

| `logging` | TurboPrint |
| ----------------- | ----------------------------------------------------- |
| `getLogger(name)` | `get_logger(name)` |
| `setLevel(...)` | `log.level.set(Level.X)` |
| `extra={...}` | `context={...}` |
| `exc_info=True` | `exception_info=sys.exc_info()` or `log.exception()` |
| `addHandler(h)` | `log.handlers.add(h)` |
| `addFilter(f)` | `log.filters.add(f)` |
| `Formatter(fmt)` | `SimpleFormatter(template)` |
| `disabled = True` | `log.status.logger.disable()` |
| `basicConfig` | `Config`, a container or a configuration file |

## Before and after

```python
import logging

from turboprint_logger import Level, get_logger

# before
logging.basicConfig(level=logging.DEBUG, format="%(levelname)s %(message)s")
old = logging.getLogger("app")
old.debug("port %s", 8000)

# after
log = get_logger("app")
log.level.set(Level.DEBUG)
log.debug(f"port {8000}")
```

Output:

```text
[date time] app | DEBUG: port 8000
```

## Differences to keep in mind

* Level numbers differ: `DEBUG=30`, `INFO=50`, `WARNING=110`, `ERROR=130`,
  `CRITICAL=150`.
* Parent handlers are **not called**; processors and filters are passed along the
  chain.
* There is no `%s` substitution — use f-strings.
* Record time is UTC.
* There is no ready-made forwarding from `logging`, see
  [integrations](integrations.md).
