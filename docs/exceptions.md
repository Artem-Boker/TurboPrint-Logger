# Исключения

**Исключение** — это сообщение Python об ошибке. Все исключения библиотеки
наследуются от `TurboPrintException`, поэтому их можно поймать одним `except`.

- Ошибки **настройки** (неверное имя, параметр, конфиг) выбрасываются сразу.
- Ошибки **во время обработки записи** программу не останавливают, а выводятся в
  `stderr`.

```python
from turboprint_logger import get_logger
from turboprint_logger.exceptions import TurboPrintException

try:
    get_logger("a..b")
except TurboPrintException as exc:
    print(type(exc).__name__)
```

Вывод:

```text
InvalidLoggerNameError
```

## Откуда импортировать

Любой класс доступен прямо из `turboprint_logger.exceptions`. Его можно взять и из
модуля своей группы:

```python
from turboprint_logger.exceptions import InvalidLevelError
from turboprint_logger.exceptions.core import InvalidLevelError as SameError

print(InvalidLevelError is SameError)
```

Вывод:

```text
True
```

## Как ловить группу ошибок

Классы образуют дерево: `except` с родителем ловит и всех его наследников.

```python
from turboprint_logger import Level
from turboprint_logger.exceptions import CoreException, LevelException

try:
    Level.register("INFO", 1)
except LevelException as exc:           # любая ошибка уровней
    print(type(exc).__name__, isinstance(exc, CoreException))
```

Вывод:

```text
LevelNameAlreadyExistsError True
```

## Имена и ключи

Неверные или зарезервированные имена. Общий родитель — `InvalidNameException`.

```python
from turboprint_logger.exceptions import (
    InvalidContainerNameError,
    InvalidContextKeyError,
    InvalidFlagKeyError,
    InvalidLevelNameError,
    InvalidLoggerNameError,
)
from turboprint_logger import Level, get_container, get_logger

cases = [
    (InvalidLoggerNameError, lambda: get_logger("a..b")),
    (InvalidContainerNameError, lambda: get_container("logging")),
    (InvalidLevelNameError, lambda: Level.register("bad name", 1)),
    (InvalidContextKeyError, lambda: get_logger("a").context.update(**{"a.b": 1})),
    (InvalidFlagKeyError, lambda: get_logger("a").flags.update(**{"a b": True})),
]
for error, action in cases:
    try:
        action()
    except error:
        print(error.__name__)
```

Вывод:

```text
InvalidLoggerNameError
InvalidContainerNameError
InvalidLevelNameError
InvalidContextKeyError
InvalidFlagKeyError
```

## Уровни

Общий родитель — `LevelException`.

```python
from turboprint_logger.exceptions import (
    InvalidLevelColorError,
    InvalidLevelEmojiError,
    InvalidLevelError,
    InvalidLevelTypeError,
    LevelNameAlreadyExistsError,
    LevelValueAlreadyExistsError,
    NegativeLevelError,
)
from turboprint_logger import Config, Level, get_logger

cases = [
    (LevelNameAlreadyExistsError, lambda: Level.register("INFO", 1)),
    (LevelValueAlreadyExistsError, lambda: Level.register("NEW", 50)),
    (NegativeLevelError, lambda: Level.register("NEW", -1)),
    (InvalidLevelColorError, lambda: Level.register("NEW", 1, color=" ")),
    (InvalidLevelEmojiError, lambda: Level.register("NEW", 1, emoji_alias="nope")),
    (InvalidLevelError, lambda: get_logger("levels.a", Config(level="LOUD"))),
    (InvalidLevelTypeError, lambda: get_logger("levels.b", Config(level=1.5))),
]
for error, action in cases:
    try:
        action()
    except error:
        print(error.__name__)
```

Вывод:

```text
LevelNameAlreadyExistsError
LevelValueAlreadyExistsError
NegativeLevelError
InvalidLevelColorError
InvalidLevelEmojiError
InvalidLevelError
InvalidLevelTypeError
```

## Контейнеры и логгеры

Прямое создание объекта или занятое имя в `clone`.

```python
from turboprint_logger.exceptions import (
    ContainerAlreadyExistsError,
    ContainerInstantiationError,
    LoggerAlreadyExistsError,
    LoggerInstantiationError,
)
from turboprint_logger import Container, Logger, get_container, get_logger

get_container("taken")
get_logger("busy")

cases = [
    (ContainerInstantiationError, lambda: Container()),
    (ContainerAlreadyExistsError, lambda: get_container("base").clone("taken")),
    (LoggerInstantiationError, lambda: Logger()),
    (LoggerAlreadyExistsError, lambda: get_logger("source").clone("busy")),
]
for error, action in cases:
    try:
        action()
    except error:
        print(error.__name__)
```

Вывод:

```text
ContainerInstantiationError
ContainerAlreadyExistsError
LoggerInstantiationError
LoggerAlreadyExistsError
```

## Плагины

Общий родитель — `PluginException`.

```python
from turboprint_logger.exceptions import (
    PluginAlreadyRegisteredError,
    PluginNotFoundError,
    PluginTypeError,
)
from turboprint_logger.core.plugins import get_filter, register_filter
from turboprint_logger.interfaces import Filter


class Other(Filter):
    def filter(self, record):
        return True

cases = [
    (PluginNotFoundError, lambda: get_filter("Missing")),
    (PluginTypeError, lambda: register_filter()(int)),
    (PluginAlreadyRegisteredError, lambda: register_filter("LevelFilter")(Other)),
]
for error, action in cases:
    try:
        action()
    except error:
        print(error.__name__)
```

Вывод:

```text
PluginNotFoundError
PluginTypeError
PluginAlreadyRegisteredError
```

## Записи и состояние логгера

Изменение записи, отсутствующий ключ, пустой `temporary`.

```python
from turboprint_logger import get_logger
from turboprint_logger.exceptions import (
    ItemNotFoundError,
    RecordMutationError,
    TemporaryMixinError,
)

log = get_logger("state")

try:
    log.info("x").message = "y"
except RecordMutationError:
    print("RecordMutationError")

try:
    log.context.__delitem__("missing")
except ItemNotFoundError:
    print("ItemNotFoundError")

try:
    with log.level.temporary():
        pass
except TemporaryMixinError:
    print("TemporaryMixinError")
```

Вывод:

```text
[дата время] state | INFO: x
RecordMutationError
ItemNotFoundError
TemporaryMixinError
```

## Обработчики

Общий родитель — `HandlerException`. Ошибки настройки файловых обработчиков
можно ловить через `FileHandlerConfigException`.

```python
from turboprint_logger.exceptions import (
    FileOpenError,
    InvalidBufferSizeError,
    InvalidFlushIntervalError,
    InvalidRotationLimitError,
    InvalidSeparatorError,
    InvalidStreamError,
    InvalidStreamFlushIntervalError,
    InvalidWhenError,
    RotationLimitRequiredError,
)
from pathlib import Path

from turboprint_logger import handlers as h

Path("folder").mkdir(exist_ok=True)

cases = [
    (FileOpenError, lambda: h.FileHandler("folder")),
    (InvalidSeparatorError, lambda: h.FileHandler("a.log", separator="")),
    (InvalidFlushIntervalError, lambda: h.FileHandler("a.log", flush_interval=0)),
    (RotationLimitRequiredError, lambda: h.RotatingFileHandler("b.log")),
    (InvalidWhenError, lambda: h.TimedRotatingFileHandler("c.log", when="X")),
    (InvalidStreamError, lambda: h.StreamHandler(object())),
    (InvalidBufferSizeError, lambda: h.BufferedStreamHandler(buffer_size=0)),
    (InvalidStreamFlushIntervalError, lambda: h.BufferedStreamHandler(flush_interval=0)),
]
for error, action in cases:
    try:
        action()
    except error:
        print(error.__name__)
```

Вывод:

```text
FileOpenError
InvalidSeparatorError
InvalidFlushIntervalError
RotationLimitRequiredError
InvalidWhenError
InvalidStreamError
InvalidBufferSizeError
InvalidStreamFlushIntervalError
```

### Ошибка закрытия

`HandlerCloseError` — обработчик не смог закрыться.

```python
from turboprint_logger.exceptions import HandlerCloseError
from turboprint_logger.handlers import StreamHandler


class Broken:
    closed = False

    def write(self, text):
        pass

    def flush(self):
        raise OSError("диск отключён")


handler = StreamHandler(Broken())
try:
    handler.close()
except HandlerCloseError:
    print("HandlerCloseError")
```

Вывод:

```text
HandlerCloseError
```

### Ошибки во время записи

`FileWriteError` (не удалась запись) и `FileClosedError` (файл оказался закрыт)
возникают при обработке записи. Программа не останавливается: сообщение попадает в
`stderr`. Обе ошибки, как и `FileOpenError`, ловятся родителем
`FileHandlerException`:

```python
from turboprint_logger.exceptions import (
    FileClosedError,
    FileHandlerException,
    FileWriteError,
)

for error in (FileWriteError, FileClosedError):
    print(issubclass(error, FileHandlerException))
```

Вывод:

```text
True
True
```

## Компоненты: фильтры и интерфейсы

Общий родитель — `ComponentException`.

```python
from turboprint_logger.exceptions import (
    InterfaceMethodNotImplementedError,
    InvalidFilterModeError,
    InvalidRateLimitError,
    SamplingRateError,
)
from turboprint_logger.filters import NameFilter, RateLimitFilter, SamplingFilter
from turboprint_logger.interfaces import Filter


class Lazy(Filter):
    def filter(self, record):
        return super().filter(record)

cases = [
    (InterfaceMethodNotImplementedError, lambda: Lazy().filter(None)),
    (SamplingRateError, lambda: SamplingFilter(2)),
    (InvalidRateLimitError, lambda: RateLimitFilter(0)),
    (InvalidFilterModeError, lambda: NameFilter("a", "like")),
]
for error, action in cases:
    try:
        action()
    except error:
        print(error.__name__)
```

Вывод:

```text
InterfaceMethodNotImplementedError
SamplingRateError
InvalidRateLimitError
InvalidFilterModeError
```

## Конфигурация

`ConfigParserError` — файл не удалось прочитать, `ConfigSpecError` — в нём неверное
значение. Общий родитель — `ConfigException`. Подробнее — в
[конфигурации](configuration.md#ошибки).

```python
from turboprint_logger import ConfigManager
from turboprint_logger.exceptions import ConfigException

try:
    ConfigManager().load_file("missing.json")
except ConfigException as exc:
    print(type(exc).__name__)
```

Вывод:

```text
ConfigParserError
```

## Декоратор retry

`RetryLimitExceededError` — не помогли все попытки. `UnknownRetryError` — защитный
случай «попытки кончились без причины», при обычной работе он не возникает. Общий
родитель — `RetryDecoratorException`.

```python
from turboprint_logger.decorators import retry
from turboprint_logger.exceptions import RetryDecoratorException


@retry(max_attempts=1, delay=0, logger="app")
def broken():
    raise OSError("нет связи")


try:
    broken()
except RetryDecoratorException as exc:
    print(type(exc).__name__)
```

Вывод (после сообщений самого декоратора):

```text
RetryLimitExceededError
```

## Переводы

`UnsupportedLanguageError` — язык не поддерживается (есть только `ru` и `en`).
`TranslationKeyError` — нет такого ключа перевода. Общий родитель —
`TranslationException`.

```python
from turboprint_logger import LocaleManager
from turboprint_logger.exceptions import UnsupportedLanguageError

try:
    LocaleManager.set("de")
except UnsupportedLanguageError as exc:
    print(exc)

print(LocaleManager.get())
```

Вывод:

```text
Locale not supported: 'de'
en
```

```python
from turboprint_logger.exceptions import TranslationException
from turboprint_logger.translate.base import t

for args in (("core.nope",), ("core.nope", "de")):
    try:
        t(*args)
    except TranslationException as exc:
        print(type(exc).__name__)
```

Вывод:

```text
TranslationKeyError
UnsupportedLanguageError
```

## Нет нужной библиотеки

`LibraryImportError` — не установлен дополнительный пакет. Он наследуется и от
`ImportError`.

```python
from turboprint_logger.exceptions import LibraryImportError
from turboprint_logger.filters import DeduplicationFilter

try:
    DeduplicationFilter()
    print("cachetools установлен")
except LibraryImportError:
    print("установите cachetools")
```

## Полный список классов

### Основа (`base`)

| Класс                 | Родитель                           |
| --------------------- | ---------------------------------- |
| `TurboPrintException` | `Exception`                        |
| `LibraryImportError`  | `TurboPrintException, ImportError` |

### Ядро (`core`)

| Класс                          | Родитель              |
| ------------------------------ | --------------------- |
| `CoreException`                | `TurboPrintException` |
| `ContainerException`           | `CoreException`       |
| `ContainerInstantiationError`  | `ContainerException`  |
| `ContainerAlreadyExistsError`  | `ContainerException`  |
| `LoggerException`              | `CoreException`       |
| `LoggerInstantiationError`     | `LoggerException`     |
| `LoggerAlreadyExistsError`     | `LoggerException`     |
| `RecordMutationError`          | `CoreException`       |
| `LevelException`               | `CoreException`       |
| `InvalidLevelError`            | `LevelException`      |
| `NegativeLevelError`           | `LevelException`      |
| `InvalidLevelColorError`       | `LevelException`      |
| `InvalidLevelEmojiError`       | `LevelException`      |
| `LevelNameAlreadyExistsError`  | `LevelException`      |
| `LevelValueAlreadyExistsError` | `LevelException`      |
| `InvalidLevelTypeError`        | `LevelException`      |
| `PluginException`              | `CoreException`       |
| `PluginNotFoundError`          | `PluginException`     |
| `PluginTypeError`              | `PluginException`     |
| `PluginAlreadyRegisteredError` | `PluginException`     |

### Конфигурация (`config`)

| Класс               | Родитель              |
| ------------------- | --------------------- |
| `ConfigException`   | `TurboPrintException` |
| `ConfigParserError` | `ConfigException`     |
| `ConfigSpecError`   | `ConfigException`     |

### Обработчики (`handlers`)

| Класс                             | Родитель                     |
| --------------------------------- | ---------------------------- |
| `HandlerException`                | `TurboPrintException`        |
| `HandlerCloseError`               | `HandlerException`           |
| `StreamHandlerException`          | `HandlerException`           |
| `InvalidStreamError`              | `StreamHandlerException`     |
| `InvalidBufferSizeError`          | `StreamHandlerException`     |
| `InvalidStreamFlushIntervalError` | `StreamHandlerException`     |
| `FileHandlerException`            | `HandlerException`           |
| `FileOpenError`                   | `FileHandlerException`       |
| `FileWriteError`                  | `FileHandlerException`       |
| `FileClosedError`                 | `FileHandlerException`       |
| `FileHandlerConfigException`      | `FileHandlerException`       |
| `InvalidSeparatorError`           | `FileHandlerConfigException` |
| `InvalidFlushIntervalError`       | `FileHandlerConfigException` |
| `InvalidWhenError`                | `FileHandlerConfigException` |
| `RotationLimitRequiredError`      | `FileHandlerConfigException` |
| `InvalidRotationLimitError`       | `FileHandlerConfigException` |

### Компоненты (`components`)

| Класс                                | Родитель              |
| ------------------------------------ | --------------------- |
| `ComponentException`                 | `TurboPrintException` |
| `InterfaceMethodNotImplementedError` | `ComponentException`  |
| `InvalidFilterModeError`             | `ComponentException`  |
| `InvalidRateLimitError`              | `ComponentException`  |
| `SamplingRateError`                  | `ComponentException`  |

### Состояние (`state`)

| Класс                 | Родитель              |
| --------------------- | --------------------- |
| `StateException`      | `TurboPrintException` |
| `ItemNotFoundError`   | `StateException`      |
| `TemporaryMixinError` | `StateException`      |

### Декораторы (`decorators`)

| Класс                     | Родитель                  |
| ------------------------- | ------------------------- |
| `DecoratorException`      | `TurboPrintException`     |
| `RetryDecoratorException` | `DecoratorException`      |
| `RetryLimitExceededError` | `RetryDecoratorException` |
| `UnknownRetryError`       | `RetryDecoratorException` |

### Проверка значений (`validation`)

| Класс                       | Родитель               |
| --------------------------- | ---------------------- |
| `ValidationException`       | `TurboPrintException`  |
| `InvalidNameException`      | `ValidationException`  |
| `InvalidContainerNameError` | `InvalidNameException` |
| `InvalidContextKeyError`    | `InvalidNameException` |
| `InvalidFlagKeyError`       | `InvalidNameException` |
| `InvalidLevelNameError`     | `InvalidNameException` |
| `InvalidLoggerNameError`    | `InvalidNameException` |
| `TranslationException`      | `ValidationException`  |
| `UnsupportedLanguageError`  | `TranslationException` |
| `TranslationKeyError`       | `TranslationException` |
