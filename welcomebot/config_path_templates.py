"""Package-local Jinja templates directory."""

from pathlib import Path


def templates_dir() -> Path:
    return Path(__file__).resolve().parent / "templates"
