# Исключения

**Исключение** — это сообщение Python об ошибке. Все исключения библиотеки
наследуются от `TurboPrintException`, поэтому их можно поймать одним `except`.

- Ошибки **настройки** (неверное имя, параметр, конфиг) выбрасываются сразу.
- Ошибки **во время обработки записи** программу не останавливают, а выводятся в
  `stderr`.

```python
from turboprint_logger import get_logger
from turboprint_logger.exceptions.base import TurboPrintException

try:
    get_logger("__main__")
except TurboPrintException as exc:
    print(type(exc).__name__)
```

Вывод:

```text
InvalidLoggerNameError
```

Все пути ниже начинаются с `turboprint_logger.exceptions.`

## Как получить и поймать каждую ошибку

### Имена и ключи (`utils`)

```python
from turboprint_logger import Level, get_container, get_logger
from turboprint_logger.exceptions.utils import (
    InvalidContainerNameError,
    InvalidContextKeyError,
    InvalidFlagKeyError,
    InvalidLevelNameError,
    InvalidLoggerNameError,
)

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

`ContainerAlreadyExistsError` (`core.container`) и `LoggerAlreadyExistsError`
(`core.logger.base`) возникают, когда в `clone` передано занятое имя.

### Уровни (`core`)

```python
from turboprint_logger import Config, Level, get_logger
from turboprint_logger.exceptions.core import (
    InvalidLevelColorError,
    InvalidLevelEmojiError,
    InvalidLevelError,
    InvalidLevelTypeError,
    LevelNameAlreadyExistsError,
    LevelValueAlreadyExistsError,
    NegativeLevelError,
)

cases = [
    (LevelNameAlreadyExistsError, lambda: Level.register("INFO", 1)),
    (LevelValueAlreadyExistsError, lambda: Level.register("NEW", 50)),
    (NegativeLevelError, lambda: Level.register("NEW", -1)),
    (InvalidLevelColorError, lambda: Level.register("NEW", 1, color=" ")),
    (InvalidLevelEmojiError, lambda: Level.register("NEW", 1, emoji_alias="nope")),
    (InvalidLevelError, lambda: get_logger("a", Config(level="LOUD"))),
    (InvalidLevelTypeError, lambda: get_logger("b", Config(level=1.5))),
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

### Объекты, записи, плагины (`core`, `managers`, `interfaces`)

```python
from turboprint_logger import Container, Logger, get_logger
from turboprint_logger.core.plugins import get_filter, register_filter
from turboprint_logger.exceptions.core import (
    ContainerInstantiationError,
    LoggerInstantiationError,
    PluginAlreadyRegisteredError,
    PluginNotFoundError,
    PluginTypeError,
    RecordMutationError,
)
from turboprint_logger.exceptions.interfaces import InterfaceMethodNotImplementedError
from turboprint_logger.exceptions.managers import ItemNotFoundError, TemporaryMixinError
from turboprint_logger.interfaces import Filter

log = get_logger("a")


class Lazy(Filter):
    def filter(self, record):
        return super().filter(record)


class Other(Filter):
    def filter(self, record):
        return True


def change_record():
    log.info("x").message = "y"


def bad_temporary():
    with log.level.temporary():
        pass


cases = [
    (ContainerInstantiationError, lambda: Container()),
    (LoggerInstantiationError, lambda: Logger()),
    (PluginNotFoundError, lambda: get_filter("Missing")),
    (PluginTypeError, lambda: register_filter()(int)),
    (PluginAlreadyRegisteredError, lambda: register_filter("LevelFilter")(Other)),
    (RecordMutationError, change_record),
    (InterfaceMethodNotImplementedError, lambda: Lazy().filter(None)),
    (ItemNotFoundError, lambda: log.context.__delitem__("missing")),
    (TemporaryMixinError, bad_temporary),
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
LoggerInstantiationError
PluginNotFoundError
PluginTypeError
PluginAlreadyRegisteredError
[дата время] a | INFO: x
RecordMutationError
InterfaceMethodNotImplementedError
ItemNotFoundError
TemporaryMixinError
```

### Обработчики и фильтры (`handlers`, `filters`)

```python
from pathlib import Path

from turboprint_logger import handlers as h
from turboprint_logger.exceptions.filters import (
    InvalidFilterModeError,
    InvalidRateLimitError,
)
from turboprint_logger.exceptions.handlers import (
    FileHandlerConfigError,
    FileOpenError,
    InvalidBufferSizeError,
    InvalidFlushIntervalError,
    InvalidSeparatorError,
    InvalidStreamError,
    InvalidStreamFlushIntervalError,
    InvalidWhenValueRotatingFileHandlerError,
    SamplingRateError,
)
from turboprint_logger.filters import NameFilter, RateLimitFilter, SamplingFilter

Path("folder").mkdir(exist_ok=True)
cases = [
    (FileOpenError, lambda: h.FileHandler("folder")),
    (InvalidSeparatorError, lambda: h.FileHandler("a.log", separator="")),
    (InvalidFlushIntervalError, lambda: h.FileHandler("a.log", flush_interval=0)),
    (FileHandlerConfigError, lambda: h.RotatingFileHandler("b.log")),
    (InvalidWhenValueRotatingFileHandlerError,
     lambda: h.TimedRotatingFileHandler("c.log", when="X")),
    (InvalidStreamError, lambda: h.StreamHandler(object())),
    (InvalidBufferSizeError, lambda: h.BufferedStreamHandler(buffer_size=0)),
    (InvalidStreamFlushIntervalError,
     lambda: h.BufferedStreamHandler(flush_interval=0)),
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
FileOpenError
InvalidSeparatorError
InvalidFlushIntervalError
FileHandlerConfigError
InvalidWhenValueRotatingFileHandlerError
InvalidStreamError
InvalidBufferSizeError
InvalidStreamFlushIntervalError
SamplingRateError
InvalidRateLimitError
InvalidFilterModeError
```

### Конфиг, библиотеки, повторы

- `managers.ConfigParserError`, `managers.ConfigSpecError` — см.
  [конфигурацию](configuration.md#ошибки).
- `decorators.RetryLimitExceededError` — см.
  [retry](decorators.md#retry-повторить-при-неудаче).
- `base.LibraryImportError` — не установлен нужный пакет:

```python
from turboprint_logger.exceptions.base import LibraryImportError
from turboprint_logger.filters import DeduplicationFilter

try:
    DeduplicationFilter()
    print("cachetools установлен")
except LibraryImportError:
    print("установите cachetools")
```

## Редкие ошибки

| Исключение                                                        | Когда                                           |
| ----------------------------------------------------------------- | ----------------------------------------------- |
| `handlers.FileWriteError`                                         | не удалась запись в файл (выводится в `stderr`) |
| `handlers.FileClosedError`                                        | файл оказался закрыт во время записи            |
| `handlers.CloseException`                                         | обработчик не смог закрыться                    |
| `decorators.UnknownRetryError`                                    | `retry` завершился без известной причины        |
| `translate.TranslateKeyError`, `translate.TranslateLanguageError` | внутренняя ошибка файлов перевода               |

Пример перехвата ошибки закрытия:

```python
from turboprint_logger.exceptions.handlers import CloseException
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
except CloseException:
    print("CloseException")
```

Вывод:

```text
CloseException
```

## Базовые классы и зарезервированные имена

В пакете `exceptions` объявлено больше классов, чем выбрасывается сейчас. Одни из них
— общие «родители» для ловли группы ошибок, другие пока нигде не используются.

```python
from turboprint_logger import Level
from turboprint_logger.exceptions.core import CoreException, LevelException

try:
    Level.register("INFO", 1)
except LevelException as exc:           # любая ошибка уровней
    print(isinstance(exc, CoreException))
```

Вывод:

```text
True
```

## Полный список классов

«Да» — класс встречается в коде библиотеки за пределами пакета `exceptions`. «Нет» —
это либо базовый класс группы, либо заготовка на будущее.

### base

| Класс                 | Родитель              | Используется |
| --------------------- | --------------------- | :----------: |
| `TurboPrintException` | `Exception`           |     нет      |
| `LibraryImportError`  | `TurboPrintException` |      да      |

### cli

| Класс          | Родитель              | Используется |
| -------------- | --------------------- | :----------: |
| `CliException` | `TurboPrintException` |     нет      |

### core

| Класс                          | Родитель              | Используется |
| ------------------------------ | --------------------- | :----------: |
| `CoreException`                | `TurboPrintException` |     нет      |
| `ContainerException`           | `CoreException`       |     нет      |
| `ContainerInstantiationError`  | `ContainerException`  |      да      |
| `ContainerAlreadyExistsError`  | `ContainerException`  |      да      |
| `LevelException`               | `CoreException`       |     нет      |
| `InvalidLevelColorError`       | `LevelException`      |      да      |
| `InvalidLevelEmojiError`       | `LevelException`      |      да      |
| `LevelNameAlreadyExistsError`  | `LevelException`      |      да      |
| `LevelValueAlreadyExistsError` | `LevelException`      |      да      |
| `NegativeLevelError`           | `LevelException`      |      да      |
| `InvalidLevelError`            | `LevelException`      |      да      |
| `InvalidLevelTypeError`        | `LevelException`      |      да      |
| `LoggerException`              | `CoreException`       |     нет      |
| `LoggerInstantiationError`     | `LoggerException`     |      да      |
| `LoggerAlreadyExistsError`     | `LoggerException`     |      да      |
| `IntrospectionException`       | `LoggerException`     |     нет      |
| `LoggerLevelsException`        | `LoggerException`     |     нет      |
| `LoggerManagersException`      | `LoggerException`     |     нет      |
| `PluginException`              | `CoreException`       |     нет      |
| `PluginNotFoundError`          | `PluginException`     |      да      |
| `PluginAlreadyRegisteredError` | `PluginException`     |      да      |
| `PluginTypeError`              | `PluginException`     |      да      |
| `RecordException`              | `CoreException`       |     нет      |
| `RecordMutationError`          | `RecordException`     |      да      |

### decorators

| Класс                          | Родитель              | Используется |
| ------------------------------ | --------------------- | :----------: |
| `DecoratorException`           | `TurboPrintException` |     нет      |
| `DeprecatedDecoratorException` | `DecoratorException`  |     нет      |
| `EventDecoratorException`      | `DecoratorException`  |     нет      |
| `RetryException`               | `DecoratorException`  |     нет      |
| `RetryLimitExceededError`      | `RetryException`      |      да      |
| `UnknownRetryError`            | `RetryException`      |      да      |
| `TimedDecoratorException`      | `DecoratorException`  |     нет      |

### filters

| Класс                          | Родитель                   | Используется |
| ------------------------------ | -------------------------- | :----------: |
| `FilterException`              | `TurboPrintException`      |     нет      |
| `NameFilterException`          | `FilterException`          |     нет      |
| `InvalidFilterModeError`       | `NameFilterException`      |      да      |
| `RateLimitFilterException`     | `FilterException`          |     нет      |
| `InvalidRateLimitError`        | `RateLimitFilterException` |      да      |
| `CallbackFilterException`      | `FilterException`          |     нет      |
| `CompositeFilterException`     | `FilterException`          |     нет      |
| `ContextFilterException`       | `FilterException`          |     нет      |
| `CooldownFilterException`      | `FilterException`          |     нет      |
| `DeduplicationFilterException` | `FilterException`          |     нет      |
| `ExceptionFilterException`     | `FilterException`          |     нет      |

### formatters

| Класс                      | Родитель              | Используется |
| -------------------------- | --------------------- | :----------: |
| `FormatterException`       | `TurboPrintException` |     нет      |
| `JsonFormatterException`   | `FormatterException`  |     нет      |
| `PlainFormatterException`  | `FormatterException`  |     нет      |
| `RegexFormatterException`  | `FormatterException`  |     нет      |
| `SimpleFormatterException` | `FormatterException`  |     нет      |

### handlers

| Класс                                      | Родитель                       | Используется |
| ------------------------------------------ | ------------------------------ | :----------: |
| `HandlerException`                         | `TurboPrintException`          |     нет      |
| `CloseException`                           | `HandlerException`             |      да      |
| `QueueHandlerException`                    | `HandlerException`             |     нет      |
| `QueueHandlerClosedError`                  | `QueueHandlerException`        |     нет      |
| `SamplingHandlerException`                 | `HandlerException`             |     нет      |
| `SamplingRateError`                        | `SamplingHandlerException`     |      да      |
| `BufferedStreamHandlerException`           | `StreamHandlerException`       |     нет      |
| `CallbackHandlerException`                 | `HandlerException`             |     нет      |
| `FileHandlerException`                     | `HandlerException`             |     нет      |
| `FileClosedError`                          | `FileHandlerException`         |      да      |
| `FileHandlerConfigError`                   | `FileHandlerException`         |      да      |
| `InvalidSeparatorError`                    | `FileHandlerConfigError`       |      да      |
| `InvalidFlushIntervalError`                | `FileHandlerConfigError`       |      да      |
| `FileOpenError`                            | `FileHandlerException`         |      да      |
| `FileWriteError`                           | `FileHandlerException`         |      да      |
| `NullHandlerException`                     | `HandlerException`             |     нет      |
| `RotatingFileHandlerException`             | `HandlerException`             |     нет      |
| `InvalidWhenValueRotatingFileHandlerError` | `RotatingFileHandlerException` |      да      |
| `RoutedHandlerException`                   | `HandlerException`             |     нет      |
| `StreamHandlerException`                   | `HandlerException`             |     нет      |
| `InvalidStreamError`                       | `StreamHandlerException`       |      да      |
| `InvalidBufferSizeError`                   | `StreamHandlerException`       |      да      |
| `InvalidStreamFlushIntervalError`          | `StreamHandlerException`       |      да      |
| `TimedRotatingFileHandlerException`        | `RotatingFileHandlerException` |     нет      |

### integrations

| Класс                         | Родитель               | Используется |
| ----------------------------- | ---------------------- | :----------: |
| `IntegrationException`        | `TurboPrintException`  |     нет      |
| `LoggingIntegrationException` | `IntegrationException` |     нет      |

### interfaces

| Класс                                | Родитель              | Используется |
| ------------------------------------ | --------------------- | :----------: |
| `InterfaceException`                 | `TurboPrintException` |     нет      |
| `InterfaceMethodNotImplementedError` | `InterfaceException`  |      да      |

### managers

| Класс                            | Родитель                 | Используется |
| -------------------------------- | ------------------------ | :----------: |
| `ManagerException`               | `TurboPrintException`    |     нет      |
| `ItemNotFoundError`              | `ManagerException`       |      да      |
| `TemporaryMixinError`            | `ManagerException`       |      да      |
| `CollectionsException`           | `ManagerException`       |     нет      |
| `ConfigManagerException`         | `ManagerException`       |     нет      |
| `ConfigParserError`              | `ConfigManagerException` |      да      |
| `ConfigSpecError`                | `ConfigManagerException` |      да      |
| `ConfigReloadError`              | `ConfigManagerException` |     нет      |
| `ConfigWatchAlreadyRunningError` | `ConfigReloadError`      |     нет      |
| `ContextManagerException`        | `ManagerException`       |     нет      |
| `FiltersManagerException`        | `ManagerException`       |     нет      |
| `FlagsManagerException`          | `ManagerException`       |     нет      |
| `FormatterManagerException`      | `ManagerException`       |     нет      |
| `HandlersManagerException`       | `ManagerException`       |     нет      |
| `LevelManagerException`          | `ManagerException`       |     нет      |
| `LocaleManagerException`         | `ManagerException`       |     нет      |
| `MetricsException`               | `ManagerException`       |     нет      |
| `NegativeMetricsCountError`      | `MetricsException`       |     нет      |
| `ProcessorsManagerException`     | `ManagerException`       |     нет      |
| `StatusManagerException`         | `ManagerException`       |     нет      |
| `TagsManagerException`           | `ManagerException`       |     нет      |

### processors

| Класс                              | Родитель              | Используется |
| ---------------------------------- | --------------------- | :----------: |
| `ProcessorException`               | `TurboPrintException` |     нет      |
| `CallbackProcessorException`       | `ProcessorException`  |     нет      |
| `FieldsProcessorException`         | `ProcessorException`  |     нет      |
| `MessageContextProcessorException` | `ProcessorException`  |     нет      |
| `SecurityProcessorException`       | `ProcessorException`  |     нет      |

### translate

| Класс                    | Родитель              | Используется |
| ------------------------ | --------------------- | :----------: |
| `TranslateException`     | `TurboPrintException` |     нет      |
| `TranslateLanguageError` | `TranslateException`  |      да      |
| `TranslateKeyError`      | `TranslateException`  |      да      |

### utils

| Класс                       | Родитель              | Используется |
| --------------------------- | --------------------- | :----------: |
| `UtilsException`            | `TurboPrintException` |     нет      |
| `NormalizerException`       | `UtilsException`      |      да      |
| `InvalidContainerNameError` | `NormalizerException` |      да      |
| `InvalidContextKeyError`    | `NormalizerException` |      да      |
| `InvalidFlagKeyError`       | `NormalizerException` |      да      |
| `InvalidLevelNameError`     | `NormalizerException` |      да      |
| `InvalidLoggerNameError`    | `NormalizerException` |      да      |
| `ReservedUtilsException`    | `UtilsException`      |     нет      |
| `StdUtilsException`         | `UtilsException`      |     нет      |
