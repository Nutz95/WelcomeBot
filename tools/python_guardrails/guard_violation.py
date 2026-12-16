from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True, slots=True)
class GuardViolation:
    """One guardrail finding with path, kind, and detail."""
    path: Path
    kind: str
    detail: str
