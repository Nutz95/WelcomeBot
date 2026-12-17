"""Screen state before health and stand pins are attached."""

from dataclasses import dataclass

from welcomebot.dialogue_turn import DialogueTurn
from welcomebot.offered_choice import OfferedChoice
from welcomebot.session_phase import SessionPhase


@dataclass(frozen=True)
class SessionViewState:
    """Phase, copy, chips, advice, and countdowns for one poll."""

    revision: int
    phase: SessionPhase
    eyebrow: str
    title: str
    hints: list[str]
    choices: list[OfferedChoice]
    advice: str
    reset_ready: bool
    input_enabled: bool
    timeout_kind: str
    timeout_total_sec: float
    timeout_remaining_sec: float
    history: list[DialogueTurn]
    stand_indexes: list[int]
    busy: bool
    guide_avatar: str
    guide_motion: str
    guide_zone: int

    def __post_init__(self) -> None:
        object.__setattr__(self, "hints", list(self.hints))
        object.__setattr__(self, "choices", list(self.choices))
        object.__setattr__(self, "history", list(self.history))
        object.__setattr__(self, "stand_indexes", list(self.stand_indexes))
