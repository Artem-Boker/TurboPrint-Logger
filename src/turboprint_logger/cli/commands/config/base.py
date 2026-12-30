from __future__ import annotations

from typer import Typer

from turboprint_logger.cli.commands import config

__all__ = ("app",)

app = Typer(help="действия c конфигурацией", no_args_is_help=True)
for name in config.__all__:
    app.command(name)(getattr(config, name).run)
