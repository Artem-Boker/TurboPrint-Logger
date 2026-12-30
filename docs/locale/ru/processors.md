# Процессоры

**Процессор** меняет запись до того, как она будет выведена: добавляет данные,
прячет секреты, подставляет значения в текст. У него два метода:

* `start(record)` — вызывается **до** фильтров и возвращает запись;
* `end(record)` — вызывается **после** обработчиков.

Добавляют процессоры так: `log.processors.add(...)` (действует и на детей) или
`container.globals.processors.add(...)`.

| Процессор                 | Что делает                                          |
| ------------------------- | --------------------------------------------------- |
| `SecurityProcessor`       | прячет пароли и токены                              |
| `MessageContextProcessor` | подставляет `${ключ}` в текст                       |
| `FieldsProcessor`         | переименовывает, удаляет, добавляет ключи контекста |
| `TimestampProcessor`      | кладёт время в контекст                             |
| `CallbackProcessor`       | вызывает ваши функции                               |

## SecurityProcessor

`SecurityProcessor(sensitive_patterns=None, mask_char="*", mask_message=True)` заменяет значения на
звёздочки по **именам ключей** контекста, в том числе во вложенных словарях и
списках и `namedtuple`. Нестроковые ключи тоже проверяются, а `-` в ключе считается
как `_` (`api-key` маскируется так же, как `api_key`). Если процессоров больше одного,
`SecurityProcessor` запускается ещё раз после остальных и маскирует то, что они
добавили.

```python
from turboprint_logger import get_logger
from turboprint_logger.processors import SecurityProcessor

log = get_logger("app")
log.processors.add(SecurityProcessor())

record = log.info(
    "вход",
    context={"login": "anna", "password": "secret", "auth": {"token": "abc"}},
)
print(dict(record.context))
```

Вывод:

```text
[дата время] app | INFO: вход
{'login': 'anna', 'password': '******', 'auth': {'token': '***'}}
```

По умолчанию ищутся ключи, оканчивающиеся на `api_key`, `api_secret`,
`access_token`, `refresh_token`, `client_secret`, `client_id`, `password`, `secret`,
`token`, `apikey`, `пароль`. Регистр не важен, `camelCase` распознаётся так же, как
`snake_case` (`clientSecret`). Свой список **заменяет** стандартный:

```python
from turboprint_logger import get_logger
from turboprint_logger.processors import SecurityProcessor

log = get_logger("app")
log.processors.add(SecurityProcessor(["^pin$"], mask_char="#"))
record = log.info("x", context={"pin": "1234", "password": "видно"})
print(dict(record.context))
```

Вывод:

```text
[дата время] app | INFO: x
{'pin': '####', 'password': 'видно'}
```

### Текст сообщения и traceback

В тексте сообщения и в traceback готовых форматтеров маскируются:

* пары `ключ=значение` и `ключ: значение`, если ключ подходит под шаблоны;
* параметры командной строки: `--password qwerty`;
* теги вида `<password>qwerty</password>`;
* данные после `Authorization: Basic`, `Token`, `ApiKey`;
* токен после `Bearer` (от 8 символов, с цифрой или точкой);
* пароль в адресе вида `scheme://user:password@host`.

```python
from turboprint_logger import get_logger
from turboprint_logger.processors import SecurityProcessor

log = get_logger("app")
log.processors.add(SecurityProcessor())
log.info("password=qwerty db://admin:hunter2@localhost")
```

Вывод:

```text
[дата время] app | INFO: password=****** db://admin:*******@localhost
```

Отключается параметром `mask_message=False`.

> **Это не гарантия.** Секрет без разделителя, например `пароль qwerty`, распознать нельзя.
> Надёжнее передавать секреты через `context`. Свой `CallbackFormatter`, читающий
> `record.exception_info`, получает исходное исключение без масок.

## MessageContextProcessor

`MessageContextProcessor(**context)` подставляет в текст значения из контекста записи
и из своих аргументов (аргументы важнее).

```python
from turboprint_logger import get_logger
from turboprint_logger.processors import MessageContextProcessor

log = get_logger("app")
log.processors.add(MessageContextProcessor(env="prod"))
log.info("${user} зашёл в ${env}, ${unknown}", context={"user": "Анна"})
```

Вывод:

```text
[дата время] app | INFO: Анна зашёл в prod, ${unknown}
```

Ставьте `SecurityProcessor` **раньше**, иначе секрет из контекста попадёт в текст.
Повторный проход уберёт из текста только то, что записано в формах выше.

## FieldsProcessor

`FieldsProcessor(rename=None, remove=None, add=None, key_ignore_case=False)` работает
с ключами контекста. Порядок: переименовать → удалить → добавить.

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

Вывод:

```text
[дата время] app | INFO: x
{'user_id': 1, 'app': 'api'}
```

`key_ignore_case=True` переводит все ключи в нижний регистр.

## TimestampProcessor

`TimestampProcessor(field="timestamp", format="iso")`; `format` — `"iso"`, `"epoch"`
или функция от `datetime`.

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

Вывод:

```text
[дата время] app | INFO: x
['epoch', 'timestamp', 'year']
str True
```

## CallbackProcessor

`CallbackProcessor(on_start=None, on_end=None)`. `on_start` **обязан вернуть
запись**.

```python
from turboprint_logger import get_logger
from turboprint_logger.processors import CallbackProcessor


def shout(record):
    record.message = record.message.upper()
    return record


log = get_logger("app")
log.processors.add(
    CallbackProcessor(on_start=shout, on_end=lambda r: print("записано"))
)
log.info("привет")
```

Вывод:

```text
[дата время] app | INFO: ПРИВЕТ
записано
```

## Правила

* Если `start` вернёт `None`, вызов логирования упадёт с `AttributeError`. Чтобы
  отбросить запись, используйте [фильтр](filters.md).
* Ошибка внутри `start` или `end` выводится в `stderr`, обработка продолжается.
* `end` не вызывается для записи, отброшенной фильтром.

Свой процессор — по [шаблону](templates/interfaces/processors.md).
