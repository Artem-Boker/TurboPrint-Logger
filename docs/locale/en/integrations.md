# Integrations and plugins

## The standard `logging` module

`install_adapter(level=logging.NOTSET)` attaches a `LoggingAdapter` handler to
the standard `logging`.

> The adapter **only counts** messages by level. It does not output them and does
> not pass them to TurboPrint loggers.

```python
import logging

from turboprint_logger import LoggingAdapter, install_adapter
from turboprint_logger.integrations.logging import logging_container

adapter = install_adapter(logging.WARNING)
print(isinstance(adapter, LoggingAdapter))

logging.getLogger("lib").warning("attention")

counts = logging_container.get_metrics()["lib"]
print({level.name: n for level, n in counts.items()})
logging.root.removeHandler(adapter)
```

Output:

```text
True
{'WARNING': 1}
```

Each call to `install_adapter` adds one more handler, and the count doubles. An
invalid name of a `logging` logger is converted to a [valid one](loggers.md#names)
(`my app` → `my_app`). Exception: a name starting with a digit (for example `2captcha`) cannot be
converted, and the error is passed to `handleError`. Other adapter errors are passed to `handleError`.

### Real message forwarding

If you need to see messages of third-party libraries, write a small bridge:

```python
import logging

from turboprint_logger import Level, get_logger


class Forward(logging.Handler):
    def emit(self, record):
        if record.levelno >= logging.ERROR:
            level = Level.ERROR
        elif record.levelno >= logging.WARNING:
            level = Level.WARNING
        else:
            level = Level.INFO
        get_logger("stdlib").log(
            level,
            record.getMessage(),
            context={"source": record.name},
            exception_info=record.exc_info,
        )


logging.getLogger().addHandler(Forward())
logging.getLogger("lib").warning("forwarded")
```

Output:

```text
[date time] stdlib | WARNING: forwarded
```

## Plugins

The **plugin registry** maps a name to a class — [configuration from a
file](configuration.md) creates components by these names. Built-in classes are
already registered.

| Register | Get |
| -------------------- | --------------- |
| `register_handler` | `get_handler` |
| `register_filter` | `get_filter` |
| `register_formatter` | `get_formatter` |
| `register_processor` | `get_processor` |

```python
from turboprint_logger import ConfigManager, get_logger
from turboprint_logger.core.plugins import get_filter, register_filter
from turboprint_logger.interfaces import Filter


@register_filter("MinLength")
class MinLength(Filter):
    def __init__(self, size=1):
        self.size = size

    def filter(self, record):
        return len(record.message) >= self.size


print(get_filter("MinLength") is MinLength)
ConfigManager().apply(
    {"loggers": {"app": {"filters": [{"name": "MinLength", "size": 5}]}}}
)
get_logger("app").info("tiny")
get_logger("app").info("long enough")
```

Output:

```text
True
[date time] app | INFO: long enough
```

The other three pairs work the same way:

```python
from turboprint_logger.core.plugins import (
    get_formatter,
    get_handler,
    get_processor,
    register_formatter,
    register_handler,
    register_processor,
)
from turboprint_logger.handlers import NullHandler
from turboprint_logger.interfaces import Formatter, Processor


@register_formatter()          # without a name the class name is used
class Short(Formatter):
    def format(self, record):
        return record.message


@register_processor("noop")
class Noop(Processor):
    pass


@register_handler("silent")
class Silent(NullHandler):
    pass


print(get_formatter("Short").__name__)
print(get_processor("noop").__name__)
print(get_handler("silent").__name__)
```

Output:

```text
Short
Noop
Silent
```

## Plugins from other packages

A package can declare its components in `pyproject.toml`:

```toml
[project.entry-points."turboprint_logger.filters"]
MinLength = "my_package.filters:MinLength"
```

Groups: `turboprint_logger.handlers`, `.filters`, `.formatters`, `.processors`.
They are not connected by themselves — call `load_entry_points`:

```python
from turboprint_logger.core.plugins import load_entry_points

loaded = load_entry_points(silent=False)   # silent=True only prints errors
for group, names in sorted(loaded.items()):
    print(group, names)
```

Output:

```text
turboprint_logger.filters []
turboprint_logger.formatters []
turboprint_logger.handlers []
turboprint_logger.processors []
```
