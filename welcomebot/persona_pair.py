"""Curated avatar + fun alias pair for gesture personalization."""

from dataclasses import dataclass


@dataclass(frozen=True)
class PersonaPair:
    id: str
    alias: str
    avatar_label: str
    avatar_asset: str
