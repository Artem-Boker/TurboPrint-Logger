# TurboPrint-Logger

**Русский** · [English](README.md)

Библиотека логирования для Python: цветной вывод, контекст и теги, фильтры, маскирование секретов, ротация файлов и настройка из JSON или YAML.

Требуется **Python 3.12+**. Версия **0.5.2**, лицензия MIT.

## Содержание

[Установка](#установка) · [Быстрый старт](#быстрый-старт) · [Уровни](#уровни) · [Логгеры](#логгеры) · [Контекст и теги](#контекст-теги-и-флаги) · [Обработчики](#обработчики) · [Форматтеры](#форматтеры) · [Фильтры](#фильтры) · [Процессоры](#процессоры) · [Декораторы](#декораторы) · [Конфигурация](#настройка-из-файла) · [Контейнеры](#контейнеры) · [logging и плагины](#стандартный-logging-и-плагины) · [CLI](#командная-строка) · [Ограничения](#что-стоит-знать-заранее) · [Разработка](#разработка)

## Установка

```bash
pip install TurboPrint-Logger
# или
uv add TurboPrint-Logger
```

Вместе с библиотекой ставятся `colorama`, `emoji` и `markupsafe`. Остальное по желанию:

| Пакет                           | Что даёт                                              |
| ------------------------------- | ----------------------------------------------------- |
| `pyyaml`                        | YAML-конфиги и `YAMLFormatter`                        |
| `cachetools`                    | `DeduplicationFilter`                                 |
| `orjson`, `msgspec` или `ujson` | другой кодировщик для `JSONFormatter`, обычно быстрее |

## Быстрый старт

```python
from turboprint_logger import Level, get_logger

log = get_logger("shop")
log.info("Магазин открыт")
log.warning("Товар заканчивается")
log.log(Level.SUCCESS, "Заказ оплачен")

try:
    1 / 0
except ZeroDivisionError:
    log.exception("Не удалось посчитать скидку")  # с traceback
```

```text
[дата время] shop | INFO: Магазин открыт
[дата время] shop | WARNING: Товар заканчивается
[дата время] shop | SUCCESS: Заказ оплачен
[дата время] shop | ERROR: Не удалось посчитать скидку
Traceback (most recent call last):
  ...
ZeroDivisionError: division by zero
```

Время выводится по UTC. По умолчанию показывается всё от `INFO` и выше.

## Уровни

| Уровни                                              | Значения                |
| --------------------------------------------------- | ----------------------- |
| `NOTSET`, `TRACE`, `VERBOSE`, `DEBUG`, `LOG`        | 0, 10, 20, 30, 40       |
| `INFO`, `NOTICE`, `SUCCESS`, `PERFORMANCE`, `EVENT` | 50, 60, 70, 80, 90      |
| `FAIL`, `WARNING`, `SECURITY`, `ERROR`, `AUDIT`     | 100, 110, 120, 130, 140 |
| `CRITICAL`, `ALERT`, `FATAL`, `EMERGENCY`           | 150, 160, 170, 180      |

Для `debug`, `info`, `warning`, `error`, `fatal` и `exception` есть отдельные методы, остальные уровни передаются в `log()`. Можно завести [свои уровни](https://turboprint-logger.readthedocs.io/ru/latest/levels.html).

```python
from turboprint_logger import Level, get_logger

log = get_logger("shop")
log.level.set(Level.DEBUG)  # понизить порог
log.debug("Теперь видно")

with log.level.temporary(Level.ERROR):
    log.info("Не выведется")
```

## Логгеры

Точка в имени задаёт вложенность: `shop.api` — потомок `shop`. Фильтры и процессоры родителя действуют на потомка, обработчики не наследуются.

```python
from turboprint_logger import get_logger

log = get_logger("shop.api")
print(log.parent.name)  # shop
```

В имени разрешены латинские буквы, цифры и `_ . -`, не может начинаться с цифры `.` или `-` и не может заканчиваться `.` или `-`. Подробнее: [логгеры](https://turboprint-logger.readthedocs.io/ru/latest/loggers.html).

## Контекст, теги и флаги

Их задают логгеру (попадут во все записи) или одному вызову. Стандартный формат их не показывает, поэтому нужен свой шаблон.

```python
from turboprint_logger import get_logger
from turboprint_logger.formatters import SimpleFormatter
from turboprint_logger.handlers import StreamHandler

log = get_logger("orders")
log.handlers.clear()  # убрать стандартный вывод, чтобы не было дублей
log.handlers.add(
    StreamHandler(formatter=SimpleFormatter("${level_name}: ${message} ${context}"))
)
log.context.update(service="api")
log.tags.add("backend")

record = log.info("Заказ создан", context={"order_id": 15}, flags={"slow": False})
print(sorted(record.tags))  # ['backend']
```

```text
INFO: Заказ создан {'service': 'api', 'order_id': 15}
['backend']
```

Подробнее: [контекст](https://turboprint-logger.readthedocs.io/ru/latest/context.html).

## Обработчики

Обработчик решает, куда отправить запись.

| Обработчик                 | Куда                                   |
| -------------------------- | -------------------------------------- |
| `StreamHandler`            | поток, по умолчанию stdout             |
| `BufferedStreamHandler`    | поток, пачками                         |
| `FileHandler`              | файл                                   |
| `SafeFileHandler`          | файл, сбрасываемый после каждой записи |
| `RotatingFileHandler`      | файл с ротацией по размеру             |
| `TimedRotatingFileHandler` | файл с ротацией по времени             |
| `RoutedHandler`            | разные обработчики по условиям         |
| `CallbackHandler`          | ваша функция                           |
| `NullHandler`              | никуда                                 |

У обработчика могут быть свои `level`, `formatter` и `filters`.

```python
from turboprint_logger import get_logger
from turboprint_logger.handlers import RotatingFileHandler

log = get_logger("shop")
log.handlers.add(
    RotatingFileHandler("logs/shop.log", max_bytes=1_000_000, backup_count=3)
)

log.info("Пишется и на экран, и в файл")
log.shutdown()  # дописать и закрыть файл
```

Старые файлы по умолчанию сжимаются в `.gz`. Если в один файл пишут несколько процессов, добавьте `multiprocess=True`. Подробнее: [обработчики](https://turboprint-logger.readthedocs.io/ru/latest/handlers.html).

## Форматтеры

| Форматтер                                         | Результат                                         |
| ------------------------------------------------- | ------------------------------------------------- |
| `SimpleFormatter`                                 | строка по шаблону, можно цветную (`colored=True`) |
| `PlainFormatter`                                  | только текст сообщения и traceback                |
| `RegexFormatter`                                  | текст с заменой по регулярному выражению          |
| `JSONFormatter`, `YAMLFormatter`, `HTMLFormatter` | поля записи                                       |
| `CallbackFormatter`                               | результат вашей функции                           |

В шаблоне доступны `${date}`, `${time}`, `${logger_name}`, `${level_name}`, `${level_emoji}`, `${message}`, `${context}`, `${tags}`, `${flags}`, `${file}`, `${function}`, `${line}` и [другие](https://turboprint-logger.readthedocs.io/ru/latest/formatters.html).

```python
from turboprint_logger import get_logger
from turboprint_logger.formatters import JSONFormatter

record = get_logger("app").info("привет", context={"id": 1})
formatter = JSONFormatter(include=["message", "context"], rename={"message": "msg"})
print(formatter.format(record))  # поля msg и context
```

## Фильтры

Фильтр решает, пропустить ли запись. Добавляется к логгеру или обработчику.

| По чему отбирают                  | Фильтры                                                                      |
| --------------------------------- | ---------------------------------------------------------------------------- |
| уровень, имя, поля записи         | `LevelFilter`, `NameFilter`, `AttributeFilter`, `RegexFilter`                |
| теги, флаги, контекст, исключение | `TagFilter`, `FlagFilter`, `ContextFilter`, `ExceptionFilter`                |
| частота и повторы                 | `RateLimitFilter`, `CooldownFilter`, `SamplingFilter`, `DeduplicationFilter` |
| время, своя логика                | `TimeFilter`, `CallbackFilter`, `CompositeFilter`                            |

```python
from turboprint_logger import get_logger
from turboprint_logger.filters import RegexFilter

log = get_logger("payments")
log.filters.add(RegexFilter("оплата.*"))  # шаблон для всей строки
log.info("Оплата прошла")  # выведется
log.info("Пинг")           # отброшено
```

Подробнее: [фильтры](https://turboprint-logger.readthedocs.io/ru/latest/filters.html).

## Процессоры

Процессор изменяет запись до вывода.

| Процессор                 | Что делает                                          |
| ------------------------- | --------------------------------------------------- |
| `SecurityProcessor`       | маскирует пароли и токены                           |
| `FieldsProcessor`         | добавляет, переименовывает и удаляет поля контекста |
| `MessageContextProcessor` | подставляет значения в `${...}` в тексте            |
| `TimestampProcessor`      | добавляет время в контекст                          |
| `CallbackProcessor`       | вызывает ваши функции                               |

```python
from turboprint_logger import get_logger
from turboprint_logger.processors import SecurityProcessor

log = get_logger("auth")
log.processors.add(SecurityProcessor())

record = log.info("вход", context={"login": "anna", "password": "secret"})
print(dict(record.context))  # {'login': 'anna', 'password': '******'}
```

> Секреты передавайте через `context`: в тексте сообщения распознаются не все варианты записи.

Подробнее: [процессоры](https://turboprint-logger.readthedocs.io/ru/latest/processors.html).

## Декораторы

| Декоратор    | Что пишет в лог                      |
| ------------ | ------------------------------------ |
| `timed`      | время выполнения                     |
| `event`      | вход, выход и ошибки функции         |
| `retry`      | попытки повторного вызова            |
| `deprecated` | предупреждение об устаревшей функции |

```python
from turboprint_logger.decorators import retry, timed


@retry(max_attempts=3, delay=0.1, exceptions=(OSError,), logger="app")
@timed(logger="app")
def fetch():
    return "ok"


fetch()
```

Если не помогла ни одна попытка, `retry` выбрасывает `RetryLimitExceededError`. `event` записывает аргументы и результат целиком, и `SecurityProcessor` может не распознать в них секреты. Подробнее: [декораторы](https://turboprint-logger.readthedocs.io/ru/latest/decorators.html).

## Настройка из файла

`logging.yaml` (нужен `pyyaml`; JSON работает без него):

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
get_logger("app").debug("настроено из файла")
```

Подробнее: [конфигурация](https://turboprint-logger.readthedocs.io/ru/latest/configuration.html).

## Контейнеры

Контейнер — отдельное дерево логгеров со своими настройками, удобен для библиотек и тестов. У нового контейнера нет обработчиков.

```python
from turboprint_logger import get_container
from turboprint_logger.handlers import StreamHandler

box = get_container("service")
box.defaults.handlers.add(StreamHandler())
box.get_logger("api").info("готов")
```

Подробнее: [контейнеры](https://turboprint-logger.readthedocs.io/ru/latest/containers.html).

## Стандартный `logging` и плагины

`install_adapter` только считает сообщения стандартного `logging`. Чтобы переслать их в TurboPrint, нужен небольшой мост:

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
logging.getLogger("lib").warning("переслано")
```

Свои фильтры, форматтеры, обработчики и процессоры можно зарегистрировать по имени и использовать в конфиге:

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

Подробнее: [интеграции и плагины](https://turboprint-logger.readthedocs.io/ru/latest/integrations.html).

## Командная строка

```bash
pip install "TurboPrint-Logger[cli]"

tp version        # версии библиотеки и CLI
tp demo levels    # таблица уровней
tp watch          # зависимости пакета
```

`tp config` работает с файлами конфигурации: создаёт, проверяет, сравнивает и объединяет их, переносит настройки из `logging`.

```bash
tp config generate prod --out logging.json
tp config validate logging.json
```

Подробнее: [CLI](https://turboprint-logger.readthedocs.io/ru/latest/cli.html).

## Что стоит знать заранее

- `get_logger(__name__)` в запускаемом файле вызовет ошибку: имя `__main__` недопустимо.
- `${...}` в файле конфигурации читается как переменная окружения: в шаблонах форматтеров пишите `$${message}`.
- `context` и `flags` логгера не видны в новых потоках.
- `globals.formatter` не используется: задавайте форматтер обработчику или логгеру.
- Traceback кэшируется в записи: `add_note()` после первого форматирования в вывод не попадёт.

Полный список: [известные проблемы и ограничения](https://turboprint-logger.readthedocs.io/ru/latest/known-issues.html).

## Разработка

```bash
uv sync --all-groups --all-extras
nox -s lint                   # ruff и ty
nox -s docs                   # документация Sphinx
```

Подробнее: [руководство разработчика](https://turboprint-logger.readthedocs.io/ru/latest/development.html) и [словарь терминов](https://turboprint-logger.readthedocs.io/ru/latest/glossary.html).
