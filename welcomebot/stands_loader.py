"""Load demo/production stands YAML into StandRecord values."""

from pathlib import Path
from typing import cast

import yaml

from welcomebot.map_pin import MapPin
from welcomebot.stand_record import StandRecord
from welcomebot.yaml_fields import YamlMap, yaml_float, yaml_int, yaml_str, yaml_str_list


def load_stands(path: Path) -> list[StandRecord]:
    """Load stands YAML into typed StandRecord values."""
    raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        raise ValueError(f"stands config must be a mapping: {path}")
    stands_raw = raw.get("stands")
    if not isinstance(stands_raw, list):
        raise ValueError(f"stands config missing stands list: {path}")
    result: list[StandRecord] = []
    for item in stands_raw:
        if not isinstance(item, dict):
            raise ValueError("each stand must be a mapping")
        result.append(_parse_stand(cast(YamlMap, item)))
    return result


def _parse_stand(item: YamlMap) -> StandRecord:
    pin_raw = item.get("map_pin")
    if not isinstance(pin_raw, dict):
        raise ValueError(f"stand {item.get('id')!r} missing map_pin")
    pin = cast(YamlMap, pin_raw)
    return StandRecord(
        id=yaml_str(item, "id"),
        index=yaml_int(item, "index"),
        title=yaml_str(item, "title"),
        short_pitch=yaml_str(item, "short_pitch"),
        tags=yaml_str_list(item, "tags"),
        subjects=yaml_str_list(item, "subjects"),
        activities=yaml_str_list(item, "activities"),
        map_pin=MapPin(x=yaml_float(pin, "x"), y=yaml_float(pin, "y")),
    )
