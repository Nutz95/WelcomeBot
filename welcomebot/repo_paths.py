"""Resolve repo-rooted config paths from the package location."""

from pathlib import Path


def repo_root() -> Path:
    """Return the WelcomeBot repository root directory."""
    return Path(__file__).resolve().parents[1]


def config_path(name: str) -> Path:
    """Return an absolute path under the repo config/ directory."""
    return repo_root() / "config" / name
