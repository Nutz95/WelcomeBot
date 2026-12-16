"""Load demo/production stands YAML into StandRecord values."""

from pathlib import Path
from typing import TypeAlias, cast

import yaml

from welcomebot.map_pin import MapPin
from welcomebot.stand_record import StandRecord

StandYamlValue: TypeAlias = str | int | float | list[str] | dict[str, float]
StandYamlMap: TypeAlias = dict[str, StandYamlValue]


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
        result.append(_parse_stand(cast(StandYamlMap, item)))
    return result


def _parse_stand(item: StandYamlMap) -> StandRecord:
    pin_raw = item.get("map_pin")
    if not isinstance(pin_raw, dict):
        raise ValueError(f"stand {item.get('id')!r} missing map_pin")
    pin = cast(dict[str, float], pin_raw)
    tags = item.get("tags")
    subjects = item.get("subjects")
    activities = item.get("activities")
    return StandRecord(
        id=_require_str(item, "id"),
        index=_require_int(item, "index"),
        title=_require_str(item, "title"),
        short_pitch=_require_str(item, "short_pitch"),
        tags=_string_list(tags if isinstance(tags, list) else None),
        subjects=_string_list(subjects if isinstance(subjects, list) else None),
        activities=_string_list(activities if isinstance(activities, list) else None),
        map_pin=MapPin(x=_require_float(pin, "x"), y=_require_float(pin, "y")),
    )


def _require_str(item: StandYamlMap, key: str) -> str:
    value = item.get(key)
    if not isinstance(value, str) or value.strip() == "":
        raise ValueError(f"missing string field {key!r}")
    return value


def _require_int(item: StandYamlMap, key: str) -> int:
    value = item.get(key)
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"missing int field {key!r}")
    return value


def _require_float(item: dict[str, float], key: str) -> float:
    value = item.get(key)
    if value is None:
        raise ValueError(f"missing float field {key!r}")
    return float(value)


def _string_list(value: list[str] | None) -> list[str]:
    if value is None:
        return []
    result: list[str] = []
    for entry in value:
        if not isinstance(entry, str):
            raise ValueError("tag lists must contain strings")
        result.append(entry)
    return result
