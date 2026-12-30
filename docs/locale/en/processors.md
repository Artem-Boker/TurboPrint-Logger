# Processors

A **processor** changes a record before it is output: adds data, hides secrets,
substitutes values into the text. It has two methods:

* `start(record)` is called **before** filters and returns the record;
* `end(record)` is called **after** handlers.

Processors are added like this: `log.processors.add(...)` (affects children too)
or `container.globals.processors.add(...)`.

| Processor | What it does |
| ------------------------- | ------------------------------------- |
| `SecurityProcessor` | hides passwords and tokens |
| `MessageContextProcessor` | substitutes `${key}` into the text |
| `FieldsProcessor` | renames, removes, adds context keys |
| `TimestampProcessor` | puts the time into the context |
| `CallbackProcessor` | calls your functions |

## SecurityProcessor

`SecurityProcessor(sensitive_patterns=None, mask_char="*", mask_message=True)`
replaces values with asterisks by the **key names** of the context, including in
nested dicts, lists and `namedtuple`. Non-string keys are checked too, and `-` in
a key counts as `_` (`api-key` is masked just like `api_key`). If there is more
than one processor, `SecurityProcessor` runs once more after the others and
masks what they added.

```python
from turboprint_logger import get_logger
from turboprint_logger.processors import SecurityProcessor

log = get_logger("app")
log.processors.add(SecurityProcessor())

record = log.info(
    "login",
    context={"login": "anna", "password": "secret", "auth": {"token": "abc"}},
)
print(dict(record.context))
```

Output:

```text
[date time] app | INFO: login
{'login': 'anna', 'password': '******', 'auth': {'token': '***'}}
```

By default keys ending in `api_key`, `api_secret`, `access_token`,
`refresh_token`, `client_secret`, `client_id`, `password`, `secret`, `token`,
`apikey`, `пароль` (Russian for “password”) are matched. Case does not matter,
`camelCase` is recognized the same way as `snake_case` (`clientSecret`). Your own
list **replaces** the standard one:

```python
from turboprint_logger import get_logger
from turboprint_logger.processors import SecurityProcessor

log = get_logger("app")
log.processors.add(SecurityProcessor(["^pin$"], mask_char="#"))
record = log.info("x", context={"pin": "1234", "password": "visible"})
print(dict(record.context))
```

Output:

```text
[date time] app | INFO: x
{'pin': '####', 'password': 'visible'}
```

### Message text and traceback

In the message text and in the traceback of ready-made formatters the following
are masked:

* `key=value` and `key: value` pairs, if the key matches the patterns;
* command-line parameters: `--password qwerty`;
* tags like `<password>qwerty</password>`;
* data after `Authorization: Basic`, `Token`, `ApiKey`;
* a token after `Bearer` (8 characters or more, with a digit or a dot);
* a password in an address like `scheme://user:password@host`.

```python
from turboprint_logger import get_logger
from turboprint_logger.processors import SecurityProcessor

log = get_logger("app")
log.processors.add(SecurityProcessor())
log.info("password=qwerty db://admin:hunter2@localhost")
```

Output:

```text
[date time] app | INFO: password=****** db://admin:*******@localhost
```

It is turned off with `mask_message=False`.

> **This is not a guarantee.** A secret without a separator, for example
> `password qwerty`, cannot be recognized. It is safer to pass secrets through
> `context`. Your own `CallbackFormatter` that reads `record.exception_info`
> gets the original exception without masks.

## MessageContextProcessor

`MessageContextProcessor(**context)` substitutes into the text values from the
record's context and from its own arguments (the arguments take priority).

```python
from turboprint_logger import get_logger
from turboprint_logger.processors import MessageContextProcessor

log = get_logger("app")
log.processors.add(MessageContextProcessor(env="prod"))
log.info("${user} signed in to ${env}, ${unknown}", context={"user": "Anna"})
```

Output:

```text
[date time] app | INFO: Anna signed in to prod, ${unknown}
```

Put `SecurityProcessor` **earlier**, otherwise a secret from the context gets
into the text. A second pass removes from the text only what is written in the
forms above.

## FieldsProcessor

`FieldsProcessor(rename=None, remove=None, add=None, key_ignore_case=False)`
works with context keys. The order is: rename → remove → add.

```python
from turboprint_logger import get_logger
from turboprint_logger.processors import FieldsProcessor

log = get_logger("app")
log.processors.add(
    FieldsProcessor(rename={"uid": "user_id"}, remove=["tmp"], add={"app": "api"})
)
record = log.info("x", context={"uid": 1, "tmp": 2})
print(dict(record.context))
```

Output:

```text
[date time] app | INFO: x
{'user_id': 1, 'app': 'api'}
```

`key_ignore_case=True` converts all keys to lowercase.

## TimestampProcessor

`TimestampProcessor(field="timestamp", format="iso")`; `format` is `"iso"`,
`"epoch"` or a function of `datetime`.

```python
from turboprint_logger import get_logger
from turboprint_logger.processors import TimestampProcessor

log = get_logger("app")
log.processors.add(
    TimestampProcessor(),
    TimestampProcessor("epoch", format="epoch"),
    TimestampProcessor("year", format=lambda moment: moment.year),
)
record = log.info("x")
print(sorted(record.context))
print(type(record.context["epoch"]).__name__, record.context["year"] > 2000)
```

Output:

```text
[date time] app | INFO: x
['epoch', 'timestamp', 'year']
str True
```

## CallbackProcessor

`CallbackProcessor(on_start=None, on_end=None)`. `on_start` **must return the
record**.

```python
from turboprint_logger import get_logger
from turboprint_logger.processors import CallbackProcessor


def shout(record):
    record.message = record.message.upper()
    return record


log = get_logger("app")
log.processors.add(
    CallbackProcessor(on_start=shout, on_end=lambda r: print("written"))
)
log.info("hello")
```

Output:

```text
[date time] app | INFO: HELLO
written
```

## Rules

* If `start` returns `None`, the logging call fails with `AttributeError`. To
  drop a record, use a [filter](filters.md).
* An error inside `start` or `end` is printed to `stderr`, processing continues.
* `end` is not called for a record dropped by a filter.

Write your own processor from the
[template](templates/interfaces/processors.md).
