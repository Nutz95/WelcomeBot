"""Assistant text plus the finish reason from one chat response."""

from dataclasses import dataclass


@dataclass(frozen=True)
class LlmCompletion:
    """content is the JSON. finish_reason length means the budget was too small."""

    content: str
    finish_reason: str
