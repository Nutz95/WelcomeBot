"""Stands demo config loads into typed records."""

from welcomebot.repo_paths import config_path
from welcomebot.stands_loader import load_stands


def test_load_demo_stands() -> None:
    stands = load_stands(config_path("stands.yaml"))
    assert len(stands) >= 5
    first = stands[0]
    assert first.id
    assert 0.0 <= first.map_pin.x <= 1.0
    assert 0.0 <= first.map_pin.y <= 1.0
