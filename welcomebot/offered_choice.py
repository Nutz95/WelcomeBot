"""One chip currently offered on the gauge."""

from dataclasses import dataclass

from welcomebot.choice_kind import ChoiceKind


@dataclass(frozen=True)
class OfferedChoice:
    """Zone 1 is the top of the cone. The reset chip is always the last zone."""

    id: str
    label: str
    zone: int
    kind: ChoiceKind
    avatar: str = ""
