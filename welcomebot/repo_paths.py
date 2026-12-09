"""Resolve repo-rooted config paths from the package location."""

from pathlib import Path


def repo_root() -> Path:
    return Path(__file__).resolve().parents[1]


def config_path(name: str) -> Path:
    return repo_root() / "config" / name
