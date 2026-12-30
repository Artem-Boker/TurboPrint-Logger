# Configuration from a file

Logging settings can be moved out of the code into a file and changed without
editing the program. `ConfigManager` does this. JSON works out of the box; YAML
needs `PyYAML`.

## First example

```python
from pathlib import Path

from turboprint_logger import ConfigManager, get_logger

Path("logging.yaml").write_text(
    """
loggers:
  app:
    level: DEBUG
    context:
      service: api
    tags: [backend]
""",
    encoding="utf-8",
)

ConfigManager().load_file("logging.yaml")
log = get_logger("app")
log.debug("configured from a file")
print(log.context.get(), log.tags.get())
```

Output:

```text
[date time] app | DEBUG: configured from a file
{'service': 'api'} {'backend'}
```

## File structure

At the top is the `loggers` key, under it logger names (`root` is the root one).
Other top-level keys are ignored.

| Logger key | What to write |
| ----------------------------------- | ---------------------------------- |
| `level` | level name or number |
| `formatter` | name or an object with `name` |
| `handlers`, `filters`, `processors` | list of names or objects with `name` |
| `context`, `flags` | object |
| `tags` | list |
| `propagate`, `status` | `true` / `false` |

For `propagate`, `status` and `flags` values, `true`/`false`, `1`/`0`,
`yes`/`no`, `on`/`off` are accepted, including in quotes. Another value or an
unknown logger key raises `ConfigSpecError`. The names of all loggers are checked
before settings are changed. `TimeFilter` takes `start` and `end` as strings
(`"09:00"`), and `ExceptionFilter` takes exception names (`KeyError`,
`module.Class`). A config imports nothing: the exception's module must already be
loaded.

A component name is its class name. Its parameters are written next to `name` or
inside `kwargs`:

```yaml
loggers:
  app:
    level: INFO
    handlers:
      - name: StreamHandler
        level: WARNING
        formatter: { name: PlainFormatter }
      - name: RotatingFileHandler
        kwargs:
          file_path: logs/app.log
          max_bytes: 1000000
          backup_count: 3
          filters:
            - { name: LevelFilter, min_level: ERROR }
    processors: [SecurityProcessor]
```

Levels (`level`, `min_level`, `max_level`, `allowed_levels`), nested `formatter`
and `filters` are converted from text automatically. What cannot be written as
text (functions, streams) cannot be set from a file: for example
`CallbackHandler` and `RoutedHandler`.

## ConfigManager methods

`ConfigManager(container=None)` configures the given container (or `default`).

| Method | Action |
| ------------------------------------------- | ------------------------------- |
| `parse_file(path)` | read a file and return a dict |
| `load_file(path, merge=False)` | read and apply |
| `apply(config, merge=False)` | apply a ready dict |
| `apply_logger(logger, config, merge=False)` | configure one logger |
| `register_parser(extension, function)` | add a file format |

Without `merge=True` a new `handlers` list replaces the old one. Replaced
handlers are closed if no other loggers, `globals` or `defaults` of this
container use them.

```python
from pathlib import Path

from turboprint_logger import ConfigManager, get_container

box = get_container("demo")
manager = ConfigManager(box)
Path("c.json").write_text('{"loggers": {"app": {"tags": ["a"]}}}', encoding="utf-8")

print(manager.parse_file("c.json"))          # only read
manager.load_file("c.json")                  # read and apply
log = box.get_logger("app")
print(log.tags.get())

manager.apply({"loggers": {"app": {"tags": ["b"]}}}, merge=True)   # extend
print(sorted(log.tags.get()))
manager.apply_logger(log, {"tags": ["c"]})                        # replace
print(log.tags.get())
```

Output:

```text
{'loggers': {'app': {'tags': ['a']}}}
{'a'}
['a', 'b']
{'c'}
```

Your own format, for example TOML:

```python
import tomllib
from pathlib import Path

from turboprint_logger import ConfigManager, get_logger

Path("log.toml").write_text('[loggers.app]\nlevel = "ERROR"\n', encoding="utf-8")

manager = ConfigManager()
manager.register_parser("toml", tomllib.loads)
manager.load_file("log.toml")
print(get_logger("app").level.get().name)
```

Output:

```text
ERROR
```

## Environment variables

`parse_file` and `load_file` replace `${NAME}` and `${NAME:default_value}` with
the values of environment variables. A string consisting of a single substitution
turns into a number or `true/false` if it looks like one. `apply(dict)`
substitutes nothing.

```python
import os
from pathlib import Path

from turboprint_logger import ConfigManager

os.environ["APP_PORT"] = "8000"
Path("e.json").write_text(
    '{"port": "${APP_PORT}", "debug": "${APP_DEBUG:false}", "url": "host:${APP_PORT}"}',
    encoding="utf-8",
)
print(ConfigManager().parse_file("e.json"))
```

Output:

```text
{'port': 8000, 'debug': False, 'url': 'host:8000'}
```

> Substitution also applies to formatter templates: `${message}` in a file will
> be taken for an environment variable. To get a literal `${message}`, write
> `$${message}`. No escaping is needed in `apply(dict)`:

```python
from turboprint_logger import ConfigManager, get_logger

ConfigManager().apply(
    {
        "loggers": {
            "app": {
                "handlers": [
                    {
                        "name": "StreamHandler",
                        "formatter": {"name": "SimpleFormatter", "template": ">> ${message}"},
                    }
                ]
            }
        }
    }
)
get_logger("app").info("template from a dict")
```

Output:

```text
>> template from a dict
```

## Errors

`ConfigParserError`: the file could not be read; `ConfigSpecError`: it contains
an invalid description.

```python
from turboprint_logger import ConfigManager
from turboprint_logger.exceptions.config import ConfigParserError, ConfigSpecError

manager = ConfigManager()
try:
    manager.load_file("missing.yaml")
except ConfigParserError as exc:
    print(type(exc).__name__)
try:
    manager.apply({"loggers": {"app": {"level": "LOUD"}}})
except ConfigSpecError as exc:
    print(type(exc).__name__)
```

Output:

```text
ConfigParserError
ConfigSpecError
```

## What to remember

* Without `merge=True` the listed lists are replaced; keys not mentioned do not
  change.
* Replaced handlers are closed only if nobody else uses them.
* First names are checked and all components are created, then loggers are
  changed: an error in the description changes nothing.
* The file is UTF-8, no larger than 10 MB.
* There is no automatic re-reading of the file.
* To check a file without applying it, use
  [`tp config validate`](cli.md).
