# TurboPrint-Logger

[Русский](README.ru.md) · **English**

A logging library for Python: colored output, context and tags, filters, secret masking, file rotation and configuration from JSON or YAML.

Requires **Python 3.12+**. Version **0.5.2**, MIT license.

## Contents

[Installation](#installation) · [Quick start](#quick-start) · [Levels](#levels) · [Loggers](#loggers) · [Context and tags](#context-tags-and-flags) · [Handlers](#handlers) · [Formatters](#formatters) · [Filters](#filters) · [Processors](#processors) · [Decorators](#decorators) · [Configuration](#configuration-from-a-file) · [Containers](#containers) · [logging and plugins](#standard-logging-and-plugins) · [CLI](#command-line) · [Limitations](#good-to-know) · [Development](#development)

## Installation

```bash
pip install TurboPrint-Logger
# or
uv add TurboPrint-Logger
```

`colorama`, `emoji` and `markupsafe` are installed with the library. The rest is optional:

| Package                        | What it adds                                        |
| ------------------------------ | --------------------------------------------------- |
| `pyyaml`                       | YAML configs and `YAMLFormatter`                    |
| `cachetools`                   | `DeduplicationFilter`                               |
| `orjson`, `msgspec` or `ujson` | another encoder for `JSONFormatter`, usually faster |

## Quick start

```python
from turboprint_logger import Level, get_logger

log = get_logger("shop")
log.info("Shop is open")
log.warning("Item is running low")
log.log(Level.SUCCESS, "Order paid")

try:
    1 / 0
except ZeroDivisionError:
    log.exception("Could not calculate the discount")  # with traceback
```

```text
[date time] shop | INFO: Shop is open
[date time] shop | WARNING: Item is running low
[date time] shop | SUCCESS: Order paid
[date time] shop | ERROR: Could not calculate the discount
Traceback (most recent call last):
  ...
ZeroDivisionError: division by zero
```

Time is shown in UTC. By default everything from `INFO` and above is shown.

## Levels

| Levels                                              | Values                  |
| --------------------------------------------------- | ----------------------- |
| `NOTSET`, `TRACE`, `VERBOSE`, `DEBUG`, `LOG`        | 0, 10, 20, 30, 40       |
| `INFO`, `NOTICE`, `SUCCESS`, `PERFORMANCE`, `EVENT` | 50, 60, 70, 80, 90      |
| `FAIL`, `WARNING`, `SECURITY`, `ERROR`, `AUDIT`     | 100, 110, 120, 130, 140 |
| `CRITICAL`, `ALERT`, `FATAL`, `EMERGENCY`           | 150, 160, 170, 180      |

`debug`, `info`, `warning`, `error`, `fatal` and `exception` have their own methods; other levels are passed to `log()`. You can also define [custom levels](https://turboprint-logger.readthedocs.io/en/latest/levels.html).

```python
from turboprint_logger import Level, get_logger

log = get_logger("shop")
log.level.set(Level.DEBUG)  # lower the threshold
log.debug("Visible now")

with log.level.temporary(Level.ERROR):
    log.info("Will not be shown")
```

## Loggers

A dot in the name sets nesting: `shop.api` is a child of `shop`. The parent's filters and processors apply to the child, handlers are not inherited.

```python
from turboprint_logger import get_logger

log = get_logger("shop.api")
print(log.parent.name)  # shop
```

Names may contain Latin letters, digits and `_ . -`, cannot start with a digit, `.` or `-`, and cannot end with `.` or `-`. More: [loggers](https://turboprint-logger.readthedocs.io/en/latest/loggers.html).

## Context, tags and flags

Set them on a logger (they go into every record) or on a single call. The default format does not show them, so you need your own template.

```python
from turboprint_logger import get_logger
from turboprint_logger.formatters import SimpleFormatter
from turboprint_logger.handlers import StreamHandler

log = get_logger("orders")
log.handlers.clear()  # remove the default output to avoid duplicates
log.handlers.add(
    StreamHandler(formatter=SimpleFormatter("${level_name}: ${message} ${context}"))
)
log.context.update(service="api")
log.tags.add("backend")

record = log.info("Order created", context={"order_id": 15}, flags={"slow": False})
print(sorted(record.tags))  # ['backend']
```

```text
INFO: Order created {'service': 'api', 'order_id': 15}
['backend']
```

More: [context](https://turboprint-logger.readthedocs.io/en/latest/context.html).

## Handlers

A handler decides where a record is sent.

| Handler                    | Destination                                |
| -------------------------- | ------------------------------------------ |
| `StreamHandler`            | a stream, stdout by default                |
| `BufferedStreamHandler`    | a stream, in batches                       |
| `FileHandler`              | a file                                     |
| `SafeFileHandler`          | a file, flushed after every record         |
| `RotatingFileHandler`      | a file rotated by size                     |
| `TimedRotatingFileHandler` | a file rotated by time                     |
| `RoutedHandler`            | different handlers depending on conditions |
| `CallbackHandler`          | your function                              |
| `NullHandler`              | nowhere                                    |

A handler can have its own `level`, `formatter` and `filters`.

```python
from turboprint_logger import get_logger
from turboprint_logger.handlers import RotatingFileHandler

log = get_logger("shop")
log.handlers.add(
    RotatingFileHandler("logs/shop.log", max_bytes=1_000_000, backup_count=3)
)

log.info("Written both to the screen and to the file")
log.shutdown()  # flush and close the file
```

Old files are compressed to `.gz` by default. If several processes write to one file, add `multiprocess=True`. More: [handlers](https://turboprint-logger.readthedocs.io/en/latest/handlers.html).

## Formatters

| Formatter                                         | Result                                                            |
| ------------------------------------------------- | ----------------------------------------------------------------- |
| `SimpleFormatter`                                 | a line built from a template, optionally colored (`colored=True`) |
| `PlainFormatter`                                  | only the message text and traceback                               |
| `RegexFormatter`                                  | text with a regular expression replacement                        |
| `JSONFormatter`, `YAMLFormatter`, `HTMLFormatter` | record fields                                                     |
| `CallbackFormatter`                               | the result of your function                                       |

Templates support `${date}`, `${time}`, `${logger_name}`, `${level_name}`, `${level_emoji}`, `${message}`, `${context}`, `${tags}`, `${flags}`, `${file}`, `${function}`, `${line}` and [more](https://turboprint-logger.readthedocs.io/en/latest/formatters.html).

```python
from turboprint_logger import get_logger
from turboprint_logger.formatters import JSONFormatter

record = get_logger("app").info("hello", context={"id": 1})
formatter = JSONFormatter(include=["message", "context"], rename={"message": "msg"})
print(formatter.format(record))  # fields msg and context
```

## Filters

A filter decides whether a record passes. It is added to a logger or a handler.

| Selects by                      | Filters                                                                      |
| ------------------------------- | ---------------------------------------------------------------------------- |
| level, name, record fields      | `LevelFilter`, `NameFilter`, `AttributeFilter`, `RegexFilter`                |
| tags, flags, context, exception | `TagFilter`, `FlagFilter`, `ContextFilter`, `ExceptionFilter`                |
| frequency and repeats           | `RateLimitFilter`, `CooldownFilter`, `SamplingFilter`, `DeduplicationFilter` |
| time, custom logic              | `TimeFilter`, `CallbackFilter`, `CompositeFilter`                            |

```python
from turboprint_logger import get_logger
from turboprint_logger.filters import RegexFilter

log = get_logger("payments")
log.filters.add(RegexFilter("payment.*"))  # pattern for the whole string
log.info("Payment completed")  # shown
log.info("Ping")               # dropped
```

More: [filters](https://turboprint-logger.readthedocs.io/en/latest/filters.html).

## Processors

A processor modifies a record before output.

| Processor                 | What it does                                    |
| ------------------------- | ----------------------------------------------- |
| `SecurityProcessor`       | masks passwords and tokens                      |
| `FieldsProcessor`         | adds, renames and removes context fields        |
| `MessageContextProcessor` | substitutes values into `${...}` in the message |
| `TimestampProcessor`      | adds the time to the context                    |
| `CallbackProcessor`       | calls your functions                            |

```python
from turboprint_logger import get_logger
from turboprint_logger.processors import SecurityProcessor

log = get_logger("auth")
log.processors.add(SecurityProcessor())

record = log.info("login", context={"login": "anna", "password": "secret"})
print(dict(record.context))  # {'login': 'anna', 'password': '******'}
```

> Pass secrets through `context`: not every notation is recognized in the message text.

More: [processors](https://turboprint-logger.readthedocs.io/en/latest/processors.html).

## Decorators

| Decorator    | What it logs                          |
| ------------ | ------------------------------------- |
| `timed`      | execution time                        |
| `event`      | function entry, exit and errors       |
| `retry`      | retry attempts                        |
| `deprecated` | a warning about a deprecated function |

```python
from turboprint_logger.decorators import retry, timed


@retry(max_attempts=3, delay=0.1, exceptions=(OSError,), logger="app")
@timed(logger="app")
def fetch():
    return "ok"


fetch()
```

If every attempt fails, `retry` raises `RetryLimitExceededError`. `event` records arguments and the result in full, and `SecurityProcessor` may not recognize secrets in them. More: [decorators](https://turboprint-logger.readthedocs.io/en/latest/decorators.html).

## Configuration from a file

`logging.yaml` (requires `pyyaml`; JSON works without it):

```yaml
loggers:
  app:
    level: DEBUG
    context:
      service: api
    handlers:
      - name: StreamHandler
        formatter: { name: JSONFormatter }
    processors: [SecurityProcessor]
```

```python
from turboprint_logger import ConfigManager, get_logger

ConfigManager().load_file("logging.yaml")
get_logger("app").debug("configured from a file")
```

More: [configuration](https://turboprint-logger.readthedocs.io/en/latest/configuration.html).

## Containers

A container is a separate logger tree with its own settings, handy for libraries and tests. A new container has no handlers.

```python
from turboprint_logger import get_container
from turboprint_logger.handlers import StreamHandler

box = get_container("service")
box.defaults.handlers.add(StreamHandler())
box.get_logger("api").info("ready")
```

More: [containers](https://turboprint-logger.readthedocs.io/en/latest/containers.html).

## Standard `logging` and plugins

`install_adapter` only counts messages from the standard `logging`. To forward them to TurboPrint you need a small bridge:

```python
import logging

from turboprint_logger import get_logger


class Forward(logging.Handler):
    def emit(self, record):
        log = get_logger("stdlib")
        method = log.error if record.levelno >= logging.ERROR else log.info
        if logging.WARNING <= record.levelno < logging.ERROR:
            method = log.warning
        method(record.getMessage(), context={"source": record.name})


logging.getLogger().addHandler(Forward())
logging.getLogger("lib").warning("forwarded")
```

You can register your own filters, formatters, handlers and processors by name and use them in a config:

```python
from turboprint_logger.core.plugins import register_filter
from turboprint_logger.interfaces import Filter


@register_filter("MinLength")
class MinLength(Filter):
    def __init__(self, size=1):
        self.size = size

    def filter(self, record):
        return len(record.message) >= self.size
```

More: [integrations and plugins](https://turboprint-logger.readthedocs.io/en/latest/integrations.html).

## Command line

```bash
pip install "TurboPrint-Logger[cli]"

tp version        # library and CLI versions
tp demo levels    # table of levels
tp watch          # package dependencies
```

`tp config` works with configuration files: it creates, validates, compares and merges them, and migrates settings from `logging`.

```bash
tp config generate prod --out logging.json
tp config validate logging.json
```

More: [CLI](https://turboprint-logger.readthedocs.io/en/latest/cli.html).

## Good to know

* `${...}` in a configuration file is read as an environment variable: in formatter templates write `$${message}`.
* A logger's `context` and `flags` are not visible in new threads.
* `globals.formatter` is not used: set the formatter on a handler or a logger.
* The traceback is cached in the record: `add_note()` after the first formatting will not appear in the output.

Full list: [known issues and limitations](https://turboprint-logger.readthedocs.io/en/latest/known-issues.html).

## Development

```bash
uv sync --all-groups --all-extras
nox -s lint                   # ruff and ty
nox -s docs                   # Sphinx documentation
```

More: [developer guide](https://turboprint-logger.readthedocs.io/en/latest/development.html) and [glossary](https://turboprint-logger.readthedocs.io/en/latest/glossary.html).
