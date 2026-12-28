# Разработка

Эта страница для тех, кто меняет саму библиотеку.

```bash
uv sync --all-groups --all-extras
```

## Сессии nox

| Команда               | Что делает                               |
| --------------------- | ---------------------------------------- |
| `nox -s tests`        | pytest                                   |
| `nox -s lints`        | `ruff check`, `ty check`                 |
| `nox -s formats`      | `ruff check --fix`, `ruff format`        |
| `nox -s check_format` | проверка без правок                      |
| `nox -s security`     | detect-secrets, bandit, pip-audit        |
| `nox -s builds`       | сборка в `dist/`                         |
| `nox -s docs`         | документация Sphinx в `docs/_build/html` |
| `nox -s clean`        | очистка                                  |

`nox` без аргументов запускает всё, кроме `check_format`.

Пока не готовы: `tests` (каталога `tests/` нет) и `builds` (вызывает команду `build`,
которой нет в группе `builds`).

## Документация

```bash
nox -s docs
```

Готовые страницы появятся в `docs/_build/html`. Сборка падает на любом
предупреждении, так же как на Read the Docs (настройки — в `.readthedocs.yaml`).
Новую страницу добавьте в один из блоков `toctree` в `docs/index.md`.

## Скрипты `dev/`

| Файл              | Назначение                                                                                 |
| ----------------- | ------------------------------------------------------------------------------------------ |
| `test-project.py` | проверяет исходники и переводы, запускает ruff и ty. **Изменяет файлы**                    |
| `project-view.py` | записывает сводку о проекте в `view.json`                                                  |
| `zip-project.ps1` | обновляет зависимости, проверяет и упаковывает проект (нужны `uv`, `nox`, `repomix`, `7z`) |
| `start.ps1`       | готовит окружение с необязательными пакетами                                               |
| `test.py`         | минимальный пробный запуск                                                                 |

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

- Внутренние ошибки выводятся через `utils.std.write_error`, а не напрямую в
  `sys.stderr`.
- Тексты сообщений берутся из каталогов `translate/ru` и `translate/en`.
- Публичные имена модуля перечисляются в `__all__`.
- Примеры в документации должны запускаться сами по себе.
