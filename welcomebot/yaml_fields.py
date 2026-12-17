"""Shared typed field readers for YAML config mappings."""

from typing import TypeAlias

YamlValue: TypeAlias = str | int | float | list[str] | dict[str, float]
YamlMap: TypeAlias = dict[str, YamlValue]


def yaml_str(item: YamlMap, key: str) -> str:
    """Read a required non-empty string field."""
    value = item.get(key)
    if not isinstance(value, str) or value.strip() == "":
        raise ValueError(f"missing string field {key!r}")
    return value


def yaml_int(item: YamlMap, key: str) -> int:
    """Read a required integer field. Booleans are not integers here."""
    value = item.get(key)
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"missing int field {key!r}")
    return value


def yaml_float(item: YamlMap, key: str) -> float:
    """Read a required numeric field as float."""
    value = item.get(key)
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"missing number field {key!r}")
    return float(value)


def yaml_str_list(item: YamlMap, key: str) -> list[str]:
    """Read a string list field. A missing field reads as empty."""
    value = item.get(key)
    if value is None:
        return []
    if not isinstance(value, list):
        raise ValueError(f"field {key!r} must be a list")
    result: list[str] = []
    for entry in value:
        if not isinstance(entry, str):
            raise ValueError(f"field {key!r} must contain strings")
        result.append(entry)
    return result
