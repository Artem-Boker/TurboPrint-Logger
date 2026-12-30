# Командная строка

Команды выполняются в терминале. Сначала установите набор `cli`:

```bash
pip install "TurboPrint-Logger[cli]"
```

`turboprint`, `tp` и `python -m turboprint_logger` — одно и то же.

| Команда | Что делает |
| -------------------- | ------------------------ |
| `tp --help` | список команд |
| `tp version` | версии библиотеки и CLI |
| `tp demo levels` | таблица уровней |
| `tp demo processing` | порядок обработки записи |
| `tp watch` | зависимости пакета |
| `tp config …` | файлы конфигурации |

`--help` есть у каждой команды.

## version

```bash
tp version
```

```text
TurboPrint-Logger
version: 0.5.2
CLI version: 0.1.0
```

## demo levels

```bash
tp demo levels               # три столбца
tp demo levels --columns 2
```

Показывает значок, имя и число каждого стандартного уровня.

## demo processing

```bash
tp demo processing
tp demo processing --update-record   # процессоры при этом меняют запись
```

```text
start global processor
start logger processor
global filter
logger filter
add metrics
global handler
logger handler
end logger processor
end global processor
```

## watch

```bash
tp watch                 # пакет и прямые зависимости
tp watch --depth 2       # на уровень глубже
tp watch --all           # также extras и необязательные пакеты
```

```text
TurboPrint-Logger 0.5.2
├── colorama 0.4.6
├── emoji 2.16.0
└── markupsafe 3.0.4
```

Версии зависят от вашей установки.

## config

Команды для [файлов конфигурации](configuration.md) в формате JSON или YAML (для YAML
нужен `pyyaml`).

| Команда | Что делает |
| ------- | ---------- |
| `generate [профиль]` | создать конфиг: `standard` (по умолчанию), `dev`, `prod`, `test`, `json`, `minimal` |
| `validate ФАЙЛ` | проверить, ничего не создавая |
| `lint ФАЙЛ` | советы; с `--strict` код 1 при замечаниях |
| `doctor [ФАЙЛ]` | версии Python и пакетов; для файла — ещё проверка и доступ к папкам логов |
| `show ФАЙЛ` | конфиг после подстановки переменных |
| `inspect ФАЙЛ ЛОГГЕР` | настройки одного логгера |
| `tree ФАЙЛ` | дерево логгеров |
| `diff ФАЙЛ1 ФАЙЛ2` | различия; код 1, если они есть |
| `merge ФАЙЛ1 ФАЙЛ2` | объединить: второй дополняет первый |
| `format ФАЙЛ` | единый порядок ключей |
| `migrate ФАЙЛ` | перенести `dictConfig` стандартного `logging` |
| `plugins` | доступные компоненты, включая плагины |

```bash
tp config generate prod --out logging.json
tp config validate logging.json          # OK
tp config tree logging.json
tp config show logging.json --to yaml
```

* `generate`, `merge` и `migrate` без `--out` печатают результат на экран. Существующий
  файл перезаписывается только с `--force`.
* `format` меняет файл только с `--write`; `--to yaml` или `--to json` меняет формат.
* `show`, `inspect` и `diff` скрывают секреты.
* `migrate` переносит потоковые и файловые обработчики, `RotatingFileHandler` и
  `NullHandler`. Форматтеры, фильтры и прочее не переносятся — команда перечислит
  пропущенное.
