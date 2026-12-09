"""Package-local Jinja templates directory."""

from pathlib import Path


def templates_dir() -> Path:
    """Return the filesystem path of the package templates folder."""
    return Path(__file__).resolve().parent / "templates"
