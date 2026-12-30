# Разработка

Эта страница для тех, кто меняет саму библиотеку.

```bash
uv sync --all-groups --all-extras
```

## Сессии nox

| Команда | Что делает |
| ----------------- | ----------------------------------------- |
| `nox -s test` | pytest |
| `nox -s lint` | `ruff check`, `ty check` |
| `nox -s format` | `ty check --fix`, `ruff check --fix`, `ruff format` |
| `nox -s docs` | документация Sphinx в `docs/_build/html` |
| `nox -s security` | detect-secrets, bandit, pip-audit |
| `nox -s build` | сборка в `dist/` |
| `nox -s clean` | очистка |

Что пока не работает:

* `nox` без аргументов: список сессий по умолчанию в `noxfile.py` не совпадает с их
  именами, поэтому запускайте сессии по одной;
* `test`: каталога `tests/` нет;
* `build`: вызывает команду `build`, которой нет в группе зависимостей `build`.

## Документация

```bash
nox -s docs
```

Готовые страницы появятся в `docs/_build/html`. Сборка падает на любом
предупреждении.
Исходники страниц лежат в `docs/locale/<язык>/`: правьте только их, копии в `docs/`
создаются при сборке.
Новую страницу добавьте в один из блоков `toctree` в `docs/locale/ru/index.md` и `docs/locale/en/index.md`.

## Структура

```text
src/turboprint_logger/
├── core/          Logger, Container, Config, Level, Record, плагины
├── interfaces/    Handler, Filter, Formatter, Processor
├── handlers/  formatters/  filters/  processors/
├── decorators/    timed, retry, event, deprecated
├── managers/      состояние логгера, ConfigManager, LocaleManager
├── integrations/  адаптер logging
├── translate/     тексты сообщений на ru и en
└── cli/  exceptions/  utils/
```

## Соглашения

* Внутренние ошибки выводятся через `utils.std.write_error`, а не напрямую в
  `sys.stderr`.
* Тексты сообщений берутся из каталогов `translate/ru` и `translate/en`.
* Публичные имена модуля перечисляются в `__all__`.
* Примеры в документации должны запускаться сами по себе.
