"""Curated avatar + fun alias pair for gesture personalization."""

from dataclasses import dataclass


@dataclass(frozen=True)
class PersonaPair:
    """One selectable avatar bundled with a fun display alias."""

    id: str
    alias: str
    avatar_label: str
    avatar_asset: str
    voice: str
