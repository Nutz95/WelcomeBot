"""Load curated avatar+alias persona pairs from YAML."""

from pathlib import Path
from typing import cast

import yaml

from welcomebot.persona_pair import PersonaPair
from welcomebot.yaml_fields import YamlMap, yaml_str


def load_personas(path: Path) -> list[PersonaPair]:
    """Load curated avatar+alias persona pairs from YAML."""
    raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        raise ValueError(f"personas config must be a mapping: {path}")
    pairs_raw = raw.get("personas")
    if not isinstance(pairs_raw, list):
        raise ValueError(f"personas config missing personas list: {path}")
    result: list[PersonaPair] = []
    for item in pairs_raw:
        if not isinstance(item, dict):
            raise ValueError("each persona must be a mapping")
        result.append(_parse_persona(cast(YamlMap, item)))
    return result


def _parse_persona(item: YamlMap) -> PersonaPair:
    return PersonaPair(
        id=yaml_str(item, "id"),
        alias=yaml_str(item, "alias"),
        avatar_label=yaml_str(item, "avatar_label"),
        avatar_asset=yaml_str(item, "avatar_asset"),
        voice=yaml_str(item, "voice"),
    )
