"""Настройки Sphinx."""

import os
import tomllib
from pathlib import Path

_pyproject = Path(__file__).resolve().parents[1] / "pyproject.toml"
_metadata = tomllib.loads(_pyproject.read_text(encoding="utf-8"))["project"]

project = "TurboPrint-Logger"
author = "Artem-Boker"
copyright = "Artem-Boker"
release = _metadata["version"]
version = release

language = "ru"
extensions = ["myst_parser", "sphinx_copybutton"]
exclude_patterns = ["_build", "Thumbs.db", ".DS_Store"]

myst_enable_extensions = ["colon_fence"]
myst_heading_anchors = 3

html_theme = "furo"
html_title = f"{project} {release}"
html_baseurl = os.environ.get("READTHEDOCS_CANONICAL_URL", "")
html_theme_options = {
    "source_repository": "https://github.com/Artem-Boker/TurboPrint-Logger/",
    "source_branch": "master",
    "source_directory": "docs/",
}
