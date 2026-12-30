# Decorators

A **decorator** is an `@something(...)` line above a function. It adds behavior
to the function without changing its code: for example, logs how long it ran.

All four decorators:

* work with ordinary and `async` functions;
* are written **with parentheses**;
* accept `logger`, a name or a `Logger` object; without it `root` is used.

The `file` and `function` fields of the record point to the place the function
was **called from**.

## timed: how long a function ran

`timed(logger=None, level=Level.EVENT, message="${function} executed in ${duration}s", duration_round=3)`

```python
from turboprint_logger.decorators import timed


@timed(logger="app", message="${function}: ${duration} s", duration_round=1)
def build():
    return "done"


print(build())
```

Output:

```text
[date time] app | EVENT: build: 0.0 s
done
```

The time is logged even if the function failed. For generators and asynchronous
generators `timed` and `event` measure the whole iteration, not the creation of
the object.

## event: entry, exit and errors

| Parameter | Default |
| --------------- | ------------------------------------------------------ |
| `level` | `Level.EVENT` |
| `error_level` | `Level.ERROR` |
| `arg_parser` | `repr`: how to show arguments |
| `entry_message` | `Calling ${function}(${args})` |
| `exit_message` | `${function} returned ${result} in ${duration}s` |
| `exc_message` | `${function} raised ${exception} in ${duration}s` |
| other names | go into the context (except `level`, `message`, `tags`) |

```python
from turboprint_logger.decorators import event


@event(logger="app", service="math")
def divide(a, b=1):
    return a / b


divide(6, b=2)
try:
    divide(1, b=0)
except ZeroDivisionError:
    print("the exception reached you")
```

Output:

```text
[date time] app | EVENT: Calling divide(6, b=2)
[date time] app | EVENT: divide returned 3.0 in …
[date time] app | EVENT: Calling divide(1, b=0)
[date time] app | ERROR: divide raised ZeroDivisionError('division by zero') in …
the exception reached you
```

If `arg_parser` or the result's `repr` fails, `<unprintable ObjectType>` is
written instead of the value, and the function runs as usual.

> Arguments and the result are recorded in full, including in the context
> (`args`, `result`). `SecurityProcessor` hides in the text only what looks like
> a `password='...'` pair, but not positional arguments and not values inside the
> context. Do not apply `event` to functions with secrets.

## retry: try again on failure

Useful for the network and other flaky operations.

| Parameter | Default | Meaning |
| ---------------------------------- | -------------- | ------------------------------------ |
| `max_attempts` | `3` | total attempts |
| `delay` | `1.0` | pause after the first failure, s |
| `backoff` | `2.0` | how many times the pause grows |
| `exceptions` | `(Exception,)` | which errors to retry on |
| `warning_level`, `warning_message` | `WARNING` | a failed attempt |
| `success_level`, `success_message` | `SUCCESS` | success after retries |
| `error_level`, `error_message` | `ERROR` | all attempts failed |

```python
from turboprint_logger.decorators import retry

calls = []


@retry(max_attempts=3, delay=0.1, exceptions=(OSError,), logger="app")
def fetch():
    calls.append(1)
    if len(calls) < 2:
        raise OSError("no connection")
    return "data"


print(fetch())
```

Output:

```text
[date time] app | WARNING: Attempt 1 for fetch failed[OSError]: no connection
[date time] app | SUCCESS: fetch succeeded after 2 attempt
data
```

If all attempts fail, `RetryLimitExceededError` is raised, and the original error
is in `__cause__`:

```python
from turboprint_logger.decorators import retry
from turboprint_logger.exceptions.decorators import RetryLimitExceededError


@retry(max_attempts=2, delay=0, logger="app", error_message="${function}: giving up")
def broken():
    raise OSError("no connection")


try:
    broken()
except RetryLimitExceededError as exc:
    print("cause:", exc.__cause__)
```

Output:

```text
[date time] app | WARNING: Attempt 1 for broken failed[OSError]: no connection
[date time] app | WARNING: Attempt 2 for broken failed[OSError]: no connection
[date time] app | ERROR: broken: giving up
cause: no connection
```

## deprecated: the function is obsolete

`deprecated(message=..., logger=None, level=Level.WARNING)`. The warning is
written on **every** call.

```python
from turboprint_logger.decorators import deprecated


@deprecated(message="${function} is deprecated, use new_api", logger="app")
def old_api():
    return 1


old_api()
```

Output:

```text
[date time] app | WARNING: old_api is deprecated, use new_api
```

## With asynchronous functions

```python
import asyncio

from turboprint_logger.decorators import deprecated, event, retry, timed


@timed(logger="app")
@event(logger="app")
@retry(logger="app", delay=0)
@deprecated(logger="app")
async def job():
    await asyncio.sleep(0)
    return 1


print(asyncio.run(job()))
```

Output:

```text
[date time] app | EVENT: Calling job()
[date time] app | WARNING: The job function has been deprecated and will be removed in a future release.
[date time] app | EVENT: job returned 1 in 0.0s
[date time] app | EVENT: job executed in 0.0s
1
```
