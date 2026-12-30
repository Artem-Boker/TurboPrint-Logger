# Quick start

In a few steps you will learn to write messages, attach data to them, save them
to a file and catch errors.

## Step 1. Get a logger

A **logger** is the object you write messages through. You do not create it
directly, you get it by name:

```python
from turboprint_logger import get_logger

log = get_logger("shop")
log.info("Shop is open")
```

Output:

```text
[date time] shop | INFO: Shop is open
```

The line contains the date and time (UTC), the logger name, the level and your
text.

## Step 2. Choose a level

A **level** shows how important a message is. By default everything from `INFO`
and above is shown, and debug messages are hidden.

```python
from turboprint_logger import Level, get_logger

log = get_logger("shop")
log.debug("Not visible yet")

log.level.set(Level.DEBUG)       # lower the threshold
log.debug("Now this is visible")
log.warning("Item is running low")
log.log(Level.SUCCESS, "Order paid")   # any level through log()
```

Output:

```text
[date time] shop | DEBUG: Now this is visible
[date time] shop | WARNING: Item is running low
[date time] shop | SUCCESS: Order paid
```

## Step 3. Attach data

You can attach **context** (key–value pairs) and **tags** (labels) to a message.
The default format does not show them, so we set our own:

```python
from turboprint_logger import get_logger
from turboprint_logger.formatters import SimpleFormatter
from turboprint_logger.handlers import StreamHandler

log = get_logger("shop")
log.handlers.clear()   # remove the default output to avoid duplicates
log.handlers.add(
    StreamHandler(formatter=SimpleFormatter("${level_name}: ${message} ${context}"))
)

log.info("Order created", context={"order_id": 15, "total": 990}, tags=["order"])
```

Output:

```text
INFO: Order created {'order_id': 15, 'total': 990}
```

## Step 4. Write to a file

A **handler** decides where a message is sent. Let's add writing to a file:

```python
from pathlib import Path

from turboprint_logger import get_logger
from turboprint_logger.handlers import FileHandler

log = get_logger("shop")
file_handler = FileHandler("logs/shop.log")   # the logs folder is created automatically
log.handlers.add(file_handler)

log.info("This message goes both to the screen and to the file")
log.flush()                                   # write everything to disk

print(Path("logs/shop.log").read_text(encoding="utf-8"))
log.shutdown()                                # close the file when done
```

Output:

```text
[date time] shop | INFO: This message goes both to the screen and to the file
[date time] shop | INFO: This message goes both to the screen and to the file
```

The first line is the screen output, the second is the file content.

## Step 5. Catch an error

```python
from turboprint_logger import get_logger

log = get_logger("shop")

try:
    1 / 0
except ZeroDivisionError:
    log.exception("Could not calculate the discount")
```

Output:

```text
[date time] shop | ERROR: Could not calculate the discount
Traceback (most recent call last):
ZeroDivisionError: division by zero
```

`exception()` is called inside `except`: the error details are saved in the
record. The traceback is printed below the message; see
[formatters](formatters.md#traceback) for more.

## What's next

[Glossary](glossary.md) · [Loggers](loggers.md) ·
[Handlers](handlers.md) · [Configuration from a file](configuration.md)
