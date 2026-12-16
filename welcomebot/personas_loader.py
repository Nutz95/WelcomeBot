"""Load curated avatar+alias persona pairs from YAML."""

from pathlib import Path
from typing import TypeAlias, cast

import yaml

from welcomebot.persona_pair import PersonaPair

PersonaYamlValue: TypeAlias = str
PersonaYamlMap: TypeAlias = dict[str, PersonaYamlValue]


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
        result.append(_parse_persona(cast(PersonaYamlMap, item)))
    return result


def _parse_persona(item: PersonaYamlMap) -> PersonaPair:
    return PersonaPair(
        id=_require_str(item, "id"),
        alias=_require_str(item, "alias"),
        avatar_label=_require_str(item, "avatar_label"),
        avatar_asset=_require_str(item, "avatar_asset"),
    )


def _require_str(item: PersonaYamlMap, key: str) -> str:
    value = item.get(key)
    if not isinstance(value, str) or value.strip() == "":
        raise ValueError(f"missing string field {key!r}")
    return value
