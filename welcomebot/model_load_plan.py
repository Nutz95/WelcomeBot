"""What to do with LM Studio models before the first visitor."""

from dataclasses import dataclass


@dataclass(frozen=True)
class ModelLoadPlan:
    """already_ready means the configured model is loaded with enough context."""

    already_ready: bool
    unload_ids: list[str]

    def __post_init__(self) -> None:
        object.__setattr__(self, "unload_ids", list(self.unload_ids))
