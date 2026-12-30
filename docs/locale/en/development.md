# Development

This page is for those who change the library itself.

```bash
uv sync --all-groups --all-extras
```

## nox sessions

| Command | What it does |
| ----------------- | ----------------------------------------- |
| `nox -s test` | pytest |
| `nox -s lint` | `ruff check`, `ty check` |
| `nox -s format` | `ty check --fix`, `ruff check --fix`, `ruff format` |
| `nox -s docs` | Sphinx documentation in `docs/_build/html` |
| `nox -s security` | detect-secrets, bandit, pip-audit |
| `nox -s build` | build into `dist/` |
| `nox -s clean` | cleanup |

What does not work yet:

* `nox` without arguments: the default session list in `noxfile.py` does not
  match their names, so run sessions one at a time;
* `test`: there is no `tests/` directory;
* `build`: calls the `build` command, which is not in the `build` dependency
  group.

## Documentation

```bash
nox -s docs
```

The finished pages appear in `docs/_build/html`. The build fails on any warning.
Page sources live in `docs/locale/<language>/`: edit only them, the copies in
`docs/` are created during the build. Add a new page to one of the `toctree`
blocks in `docs/locale/ru/index.md` and `docs/locale/en/index.md`.

## Structure

```text
src/turboprint_logger/
├── core/          Logger, Container, Config, Level, Record, plugins
├── interfaces/    Handler, Filter, Formatter, Processor
├── handlers/  formatters/  filters/  processors/
├── decorators/    timed, retry, event, deprecated
├── managers/      logger state, ConfigManager, LocaleManager
├── integrations/  logging adapter
├── translate/     message texts in ru and en
└── cli/  exceptions/  utils/
```

## Conventions

* Internal errors are printed through `utils.std.write_error`, not directly to
  `sys.stderr`.
* Message texts are taken from the `translate/ru` and `translate/en` catalogs.
* A module's public names are listed in `__all__`.
* Examples in the documentation must run on their own.
