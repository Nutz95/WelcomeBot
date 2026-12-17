"""Prompt fields for the next model call."""

from dataclasses import dataclass


@dataclass(frozen=True)
class TurnView:
    """Opening turn versus a follow-up that already has a history."""

    guide_alias: str
    guide_voice: str
    history_block: str
    last_choice: str
    opening: bool
