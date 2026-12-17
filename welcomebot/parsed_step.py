"""One structured step returned by the model."""

from dataclasses import dataclass

from welcomebot.parsed_choice import ParsedChoice
from welcomebot.step_kind import StepKind


@dataclass(frozen=True)
class ParsedStep:
    """Ask carries choices and no stands; finish carries stands and no choices."""

    kind: StepKind
    prompt: str
    choices: list[ParsedChoice]
    stand_indexes: list[int]

    def __post_init__(self) -> None:
        object.__setattr__(self, "choices", list(self.choices))
        object.__setattr__(self, "stand_indexes", list(self.stand_indexes))
        if self.kind == StepKind.ask and not self.choices:
            raise ValueError("ask step needs at least one choice")
        if self.kind == StepKind.finish and self.choices:
            raise ValueError("finish step must not carry choices")
        if self.kind == StepKind.finish and not self.stand_indexes:
            raise ValueError("finish step needs at least one stand index")
