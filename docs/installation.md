# Установка

## Что понадобится

Python **3.12 или новее**. Проверить версию:

```bash
python --version
```

## Установить библиотеку

Выполните в терминале одну из команд:

```bash
pip install TurboPrint-Logger     # обычный способ
uv add TurboPrint-Logger          # если проект ведётся через uv
```

Вместе с ней установятся `colorama` (цвета), `emoji` (значки уровней) и
`markupsafe` (безопасный HTML).

## Проверить, что всё работает

```python
from turboprint_logger import __version__, get_logger

print(__version__)
get_logger("app").info("Всё работает")
```

Вывод:

```text
0.4.1
[дата время] app | INFO: Всё работает
```

## Командная строка (по желанию)

Чтобы пользоваться командой [`tp`](cli.md), нужен набор `cli`:

```bash
pip install "TurboPrint-Logger[cli]"
```

## Дополнительные пакеты (по желанию)

Ставьте их только тогда, когда нужна соответствующая возможность.

| Пакет                           | Что даёт                       | Что будет без него          |
| ------------------------------- | ------------------------------ | --------------------------- |
| `PyYAML`                        | YAML-конфиги и `YAMLFormatter` | ошибка при обращении к YAML |
| `cachetools`                    | `DeduplicationFilter`          | `LibraryImportError`        |
| `orjson`, `msgspec` или `ujson` | более быстрый `JSONFormatter`  | работает стандартный `json` |

```bash
pip install pyyaml cachetools orjson
```
