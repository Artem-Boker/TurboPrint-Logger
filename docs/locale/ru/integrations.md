# Интеграции и плагины

## Стандартный модуль `logging`

`install_adapter(level=logging.NOTSET)` подключает к стандартному `logging`
обработчик `LoggingAdapter`.

> Адаптер **только считает** сообщения по уровням. Он их не выводит и не передаёт в
> логгеры TurboPrint.

```python
import logging

from turboprint_logger import LoggingAdapter, install_adapter
from turboprint_logger.integrations.logging import logging_container

adapter = install_adapter(logging.WARNING)
print(isinstance(adapter, LoggingAdapter))

logging.getLogger("lib").warning("внимание")

counts = logging_container.get_metrics()["lib"]
print({level.name: n for level, n in counts.items()})
logging.root.removeHandler(adapter)
```

Вывод:

```text
True
{'WARNING': 1}
```

Каждый вызов `install_adapter` добавляет ещё один обработчик, и счёт удваивается.
Недопустимое имя `logging`-логгера приводится к [допустимому](loggers.md#%D0%B8%D0%BC%D0%B5%D0%BD%D0%B0)
(`my app` → `my_app`). Исключение: имя, начинающееся с цифры (например, `2captcha`), привести
не удаётся, и ошибка передаётся в `handleError`. Прочие ошибки адаптера передаются в `handleError`.

### Настоящая пересылка сообщений

Если нужно видеть сообщения чужих библиотек, напишите маленький мост:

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
logging.getLogger("lib").warning("переслано")
```

Вывод:

```text
[дата время] stdlib | WARNING: переслано
```

## Плагины

**Реестр плагинов** сопоставляет имя и класс — по этим именам
[конфигурация из файла](configuration.md) создаёт компоненты. Встроенные классы уже
зарегистрированы.

| Зарегистрировать | Получить |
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
get_logger("app").info("мало")
get_logger("app").info("достаточно длинное")
```

Вывод:

```text
True
[дата время] app | INFO: достаточно длинное
```

Остальные три пары работают так же:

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


@register_formatter()          # без имени берётся имя класса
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

Вывод:

```text
Short
Noop
Silent
```

## Плагины из других пакетов

Пакет может объявить свои компоненты в `pyproject.toml`:

```toml
[project.entry-points."turboprint_logger.filters"]
MinLength = "my_package.filters:MinLength"
```

Группы: `turboprint_logger.handlers`, `.filters`, `.formatters`, `.processors`. Сами
они не подключаются — вызовите `load_entry_points`:

```python
from turboprint_logger.core.plugins import load_entry_points

loaded = load_entry_points(silent=False)   # silent=True только печатает ошибки
for group, names in sorted(loaded.items()):
    print(group, names)
```

Вывод:

```text
turboprint_logger.filters []
turboprint_logger.formatters []
turboprint_logger.handlers []
turboprint_logger.processors []
```
