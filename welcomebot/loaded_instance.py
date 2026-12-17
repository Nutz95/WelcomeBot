"""One model LM Studio currently reports."""

from dataclasses import dataclass


@dataclass(frozen=True)
class LoadedInstance:
    """Identity, whether it is in memory, and the context it was loaded with."""

    instance_id: str
    model_key: str
    context_tokens: int
    loaded: bool
