"""Persona pairs load as avatar+alias records."""

from welcomebot.personas_loader import load_personas
from welcomebot.repo_paths import config_path


def test_load_demo_personas() -> None:
    personas = load_personas(config_path("personas.yaml"))
    assert len(personas) >= 4
    assert personas[0].alias
    assert personas[0].avatar_asset
    assert personas[0].voice
