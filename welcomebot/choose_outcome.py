"""What a locked zone should do to the session."""

from dataclasses import dataclass


@dataclass(frozen=True)
class ChooseOutcome:
    """Accepted locks either restart locally or ask the model for the next step."""

    accepted: bool
    run_model: bool
