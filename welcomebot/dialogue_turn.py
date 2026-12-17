"""One question the visitor already answered."""

from dataclasses import dataclass


@dataclass(frozen=True)
class DialogueTurn:
    """Shown in the trail and sent back to the model."""

    prompt: str
    choice_label: str
