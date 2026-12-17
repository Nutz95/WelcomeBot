"""Eyebrow, title, and hints for one session phase."""

from dataclasses import dataclass


@dataclass(frozen=True)
class PhaseCopy:
    """Empty title means the session prompt is the title (ask phase)."""

    eyebrow: str
    title: str
    hints: list[str]

    def __post_init__(self) -> None:
        object.__setattr__(self, "hints", list(self.hints))
