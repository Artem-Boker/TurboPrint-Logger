# Exceptions

An **exception** is Python's error message. All exceptions of the library inherit
from `TurboPrintException`, so they can be caught with a single `except`.

* **Setup** errors (invalid name, parameter, config) are raised immediately.
* Errors **while processing a record** do not stop the program but are printed to
  `stderr`.

```python
from turboprint_logger import get_logger
from turboprint_logger.exceptions import TurboPrintException

try:
    get_logger("a..b")
except TurboPrintException as exc:
    print(type(exc).__name__)
```

Output:

```text
InvalidLoggerNameError
```

## Where to import from

Any class is available straight from `turboprint_logger.exceptions`. You can also
take it from the module of its group:

```python
from turboprint_logger.exceptions import InvalidLevelError
from turboprint_logger.exceptions.core import InvalidLevelError as SameError

print(InvalidLevelError is SameError)
```

Output:

```text
True
```

## Catching a group of errors

The classes form a tree: `except` with a parent also catches all its
descendants.

```python
from turboprint_logger import Level
from turboprint_logger.exceptions import CoreException, LevelException

try:
    Level.register("INFO", 1)
except LevelException as exc:           # any level error
    print(type(exc).__name__, isinstance(exc, CoreException))
```

Output:

```text
LevelNameAlreadyExistsError True
```

## Names and keys

Invalid or reserved names. The common parent is `InvalidNameException`.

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

Output:

```text
InvalidLoggerNameError
InvalidContainerNameError
InvalidLevelNameError
InvalidContextKeyError
InvalidFlagKeyError
```

## Levels

The common parent is `LevelException`.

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

Output:

```text
LevelNameAlreadyExistsError
LevelValueAlreadyExistsError
NegativeLevelError
InvalidLevelColorError
InvalidLevelEmojiError
InvalidLevelError
InvalidLevelTypeError
```

## Containers and loggers

Direct creation of an object, or a taken name in `clone`.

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

Output:

```text
ContainerInstantiationError
ContainerAlreadyExistsError
LoggerInstantiationError
LoggerAlreadyExistsError
```

## Plugins

The common parent is `PluginException`.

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

Output:

```text
PluginNotFoundError
PluginTypeError
PluginAlreadyRegisteredError
```

## Records and logger state

Changing a record, a missing key, an empty `temporary`.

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

Output:

```text
[date time] state | INFO: x
RecordMutationError
ItemNotFoundError
TemporaryMixinError
```

## Handlers

The common parent is `HandlerException`. Setup errors of file handlers can be
caught with `FileHandlerConfigException`.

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

Output:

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

### Closing error

`HandlerCloseError`: a handler could not close.

```python
from turboprint_logger.exceptions import HandlerCloseError
from turboprint_logger.handlers import StreamHandler


class Broken:
    closed = False

    def write(self, text):
        pass

    def flush(self):
        raise OSError("disk unplugged")


handler = StreamHandler(Broken())
try:
    handler.close()
except HandlerCloseError:
    print("HandlerCloseError")
```

Output:

```text
HandlerCloseError
```

### Errors while writing

`FileWriteError` (writing failed) and `FileClosedError` (the file turned out to
be closed) arise while a record is processed. The program does not stop: the
message goes to `stderr`. Both errors, like `FileOpenError`, are caught by the
parent `FileHandlerException`:

```python
from turboprint_logger.exceptions import (
    FileClosedError,
    FileHandlerException,
    FileWriteError,
)

for error in (FileWriteError, FileClosedError):
    print(issubclass(error, FileHandlerException))
```

Output:

```text
True
True
```

## Components: filters and interfaces

The common parent is `ComponentException`.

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

Output:

```text
InterfaceMethodNotImplementedError
SamplingRateError
InvalidRateLimitError
InvalidFilterModeError
```

## Configuration

`ConfigParserError`: the file could not be read; `ConfigSpecError`: it contains
an invalid value. The common parent is `ConfigException`. More in
[configuration](configuration.md#errors).

```python
from turboprint_logger import ConfigManager
from turboprint_logger.exceptions import ConfigException

try:
    ConfigManager().load_file("missing.json")
except ConfigException as exc:
    print(type(exc).__name__)
```

Output:

```text
ConfigParserError
```

## The retry decorator

`RetryLimitExceededError`: all attempts failed. `UnknownRetryError` is a
safeguard for “attempts ran out for no reason”; it does not occur in normal
operation. The common parent is `RetryDecoratorException`.

```python
from turboprint_logger.decorators import retry
from turboprint_logger.exceptions import RetryDecoratorException


@retry(max_attempts=1, delay=0, logger="app")
def broken():
    raise OSError("no connection")


try:
    broken()
except RetryDecoratorException as exc:
    print(type(exc).__name__)
```

Output (after the decorator's own messages):

```text
RetryLimitExceededError
```

## Translations

`UnsupportedLanguageError`: the language is not supported (there are only `ru`
and `en`). `TranslationKeyError`: there is no such translation key. The common
parent is `TranslationException`.

```python
from turboprint_logger import LocaleManager
from turboprint_logger.exceptions import UnsupportedLanguageError

try:
    LocaleManager.set("de")
except UnsupportedLanguageError as exc:
    print(exc)

print(LocaleManager.get())
```

Output:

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

Output:

```text
TranslationKeyError
UnsupportedLanguageError
```

## A required library is missing

`LibraryImportError`: an additional package is not installed. It also inherits
from `ImportError`.

```python
from turboprint_logger.exceptions import LibraryImportError
from turboprint_logger.filters import DeduplicationFilter

try:
    DeduplicationFilter()
    print("cachetools is installed")
except LibraryImportError:
    print("install cachetools")
```

## Full list of classes

### Base (`base`)

| Class | Parent   |
| --------------------- | ---------------------------------- |
| `TurboPrintException` | `Exception` |
| `LibraryImportError` | `TurboPrintException, ImportError` |

### Core (`core`)

| Class | Parent   |
| ------------------------------ | --------------------- |
| `CoreException` | `TurboPrintException` |
| `ContainerException` | `CoreException` |
| `ContainerInstantiationError` | `ContainerException` |
| `ContainerAlreadyExistsError` | `ContainerException` |
| `LoggerException` | `CoreException` |
| `LoggerInstantiationError` | `LoggerException` |
| `LoggerAlreadyExistsError` | `LoggerException` |
| `RecordMutationError` | `CoreException` |
| `LevelException` | `CoreException` |
| `InvalidLevelError` | `LevelException` |
| `NegativeLevelError` | `LevelException` |
| `InvalidLevelColorError` | `LevelException` |
| `InvalidLevelEmojiError` | `LevelException` |
| `LevelNameAlreadyExistsError` | `LevelException` |
| `LevelValueAlreadyExistsError` | `LevelException` |
| `InvalidLevelTypeError` | `LevelException` |
| `PluginException` | `CoreException` |
| `PluginNotFoundError` | `PluginException` |
| `PluginTypeError` | `PluginException` |
| `PluginAlreadyRegisteredError` | `PluginException` |

### Configuration (`config`)

| Class | Parent   |
| ------------------- | --------------------- |
| `ConfigException` | `TurboPrintException` |
| `ConfigParserError` | `ConfigException` |
| `ConfigSpecError` | `ConfigException` |

### Handlers (`handlers`)

| Class | Parent   |
| --------------------------------- | ---------------------------- |
| `HandlerException` | `TurboPrintException` |
| `HandlerCloseError` | `HandlerException` |
| `StreamHandlerException` | `HandlerException` |
| `InvalidStreamError` | `StreamHandlerException` |
| `InvalidBufferSizeError` | `StreamHandlerException` |
| `InvalidStreamFlushIntervalError` | `StreamHandlerException` |
| `FileHandlerException` | `HandlerException` |
| `FileOpenError` | `FileHandlerException` |
| `FileWriteError` | `FileHandlerException` |
| `FileClosedError` | `FileHandlerException` |
| `FileHandlerConfigException` | `FileHandlerException` |
| `InvalidSeparatorError` | `FileHandlerConfigException` |
| `InvalidFlushIntervalError` | `FileHandlerConfigException` |
| `InvalidWhenError` | `FileHandlerConfigException` |
| `RotationLimitRequiredError` | `FileHandlerConfigException` |
| `InvalidRotationLimitError` | `FileHandlerConfigException` |

### Components (`components`)

| Class | Parent   |
| ------------------------------------ | --------------------- |
| `ComponentException` | `TurboPrintException` |
| `InterfaceMethodNotImplementedError` | `ComponentException` |
| `InvalidFilterModeError` | `ComponentException` |
| `InvalidRateLimitError` | `ComponentException` |
| `SamplingRateError` | `ComponentException` |

### State (`state`)

| Class | Parent   |
| --------------------- | --------------------- |
| `StateException` | `TurboPrintException` |
| `ItemNotFoundError` | `StateException` |
| `TemporaryMixinError` | `StateException` |

### Decorators (`decorators`)

| Class | Parent   |
| ------------------------- | ------------------------- |
| `DecoratorException` | `TurboPrintException` |
| `RetryDecoratorException` | `DecoratorException` |
| `RetryLimitExceededError` | `RetryDecoratorException` |
| `UnknownRetryError` | `RetryDecoratorException` |

### Value checks (`validation`)

| Class | Parent   |
| --------------------------- | ---------------------- |
| `ValidationException` | `TurboPrintException` |
| `InvalidNameException` | `ValidationException` |
| `InvalidContainerNameError` | `InvalidNameException` |
| `InvalidContextKeyError` | `InvalidNameException` |
| `InvalidFlagKeyError` | `InvalidNameException` |
| `InvalidLevelNameError` | `InvalidNameException` |
| `InvalidLoggerNameError` | `InvalidNameException` |
| `TranslationException` | `ValidationException` |
| `UnsupportedLanguageError` | `TranslationException` |
| `TranslationKeyError` | `TranslationException` |
