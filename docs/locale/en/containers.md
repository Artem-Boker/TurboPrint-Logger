# Containers

A **container** is a separate “world” of loggers: its own tree, its own default
settings and its own shared handlers. The `default` container is enough for an
ordinary program. A separate one is needed, for example, by a library, so as not
to change the application's settings, and by tests.

## Get a container

```python
from turboprint_logger import Container, get_container, get_default_container

box = get_container("Service")
print(box.name)
print(box is Container.get_container("service"))
print(get_default_container().name, get_container() is get_default_container())
```

Output:

```text
service
True
default True
```

The name `logging` is taken. `Container()` cannot be created directly.

| Container | Default handlers | Threshold |
| ----------- | ------------------------ | --------- |
| `default` | colored screen output | `INFO` |
| any new one | **none** | `NOTSET` |

## Your first container

A new container has no handlers — without them nothing is shown.

```python
from turboprint_logger import Level, get_container
from turboprint_logger.formatters import SimpleFormatter
from turboprint_logger.handlers import StreamHandler

box = get_container("service")
box.defaults.handlers.add(
    StreamHandler(formatter=SimpleFormatter("[service] ${logger_name}: ${message}"))
)
box.defaults.level.set(Level.DEBUG)

box.get_logger("api").debug("ready")
```

Output:

```text
[service] api: ready
```

## `defaults`: values for new loggers

`box.defaults` contains `level`, `formatter`, `handlers`, `filters`,
`processors`, `context`, `tags`. They are applied **when a logger is created** to
whatever its `Config` does not set. Existing loggers do not change. `level` has
an order: an explicit level in `Config`, then the parent's explicitly set level,
then `defaults.level`. `flags` and `status` from `defaults` are not applied.

```python
from turboprint_logger import get_container

box = get_container("demo")
box.defaults.context.update(app="shop")
box.defaults.tags.add("prod")

log = box.get_logger("api")
print(log.context.get(), log.tags.get())
```

Output:

```text
{'app': 'shop'} {'prod'}
```

## Settings by name prefix

`set_default_config_for(prefix, config)` sets the settings of all future loggers
whose name starts that way. The longest matching prefix wins.

```python
from turboprint_logger import Config, Level, get_container

box = get_container("demo")
box.set_default_config_for("db", Config(level=Level.WARNING))
box.set_default_config_for("db.debug", Config(level=Level.TRACE))

print(box.get_logger("db.pool").level.get().name)
print(box.get_logger("db.debug.sql").level.get().name)
```

Output:

```text
WARNING
TRACE
```

If you pass `config` straight to `get_logger`, the prefix one is not used at all.

## `globals`: shared by all loggers

`box.globals` affects all loggers of the container, including existing ones.

```python
from turboprint_logger import get_container
from turboprint_logger.filters import LevelFilter
from turboprint_logger.handlers import CallbackHandler
from turboprint_logger.processors import SecurityProcessor

box = get_container("demo")
box.globals.processors.add(SecurityProcessor())
box.globals.filters.add(LevelFilter(allowed_levels=None))
box.globals.handlers.add(
    CallbackHandler(lambda r: print("shared:", r.logger.name, dict(r.context)))
)

box.get_logger("a").info("one", context={"password": "qwerty"})
box.get_logger("b").info("two")
```

Output:

```text
shared: a {'password': '******'}
shared: b {}
```

`globals.level` is an additional threshold: a record must pass both it and the
logger's level. `globals.context`, `.tags`, `.flags` are added to every record;
when keys match, the logger's and the call's values take priority.
`globals.formatter` is not used.

| Setting | Action |
| --------------------------------------------------- | ------------------------------- |
| `globals.status.global_handlers`, `.global_filters` | turn off shared ones |
| `globals.status.handlers`, `.filters` | turn off **local** ones for all |
| `globals.propagate = False` | do not take parents' processors |

```python
from turboprint_logger import get_container
from turboprint_logger.handlers import CallbackHandler

box = get_container("demo")
box.globals.handlers.add(CallbackHandler(lambda r: print("shared", r.message)))
log = box.get_logger("a")
log.handlers.add(CallbackHandler(lambda r: print("own", r.message)))

box.globals.status.handlers.disable()
log.info("1")
box.globals.status.handlers.enable()
box.globals.status.global_handlers.disable()
log.info("2")
```

Output:

```text
shared 1
own 2
```

## Container operations

| Method | Action |
| -------------------------- | ----------------------------------------------------- |
| `get_logger(name, config)` | get or create a logger |
| `configure(config)` | apply settings to all loggers |
| `get_metrics()` | counters for all loggers |
| `clone(name)` | a new container with the same settings, no loggers |
| `unregister_logger(log)` | forget a logger |
| `register_logger(log)` | bring it back |
| `flush()` | write out the buffers of all handlers |
| `shutdown()` | close everything and forget the loggers |

```python
from turboprint_logger import Config, Level, get_container

box = get_container("demo")
log = box.get_logger("api")

box.configure(Config(level=Level.ERROR))
print(log.level.get().name)

log.error("error")
metrics = box.get_metrics()["api"]
print({level.name: n for level, n in metrics.items()})

copy = box.clone("demo_copy")
print(copy.name)

box.unregister_logger(log)
print(box.get_logger("api") is log)
box.register_logger(log)
print(box.get_logger("api") is log)

box.flush()
box.shutdown()
print(box.get_metrics())
```

Output:

```text
ERROR
{'ERROR': 1}
demo_copy
False
True
{}
```

`clone` uses the same handler objects. If an explicitly passed name is taken,
`ContainerAlreadyExistsError` is raised; the default name gets a number
(`demo_clone2`). `container.shutdown` also closes the handlers from `defaults`
and `globals`. `shutdown` of a single logger does not close a handler that
someone else uses.
