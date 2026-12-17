"""One countdown the UI can draw as a progress bar."""

from dataclasses import dataclass


@dataclass(frozen=True)
class TimeoutView:
    """Kind is reading, idle, or empty when no countdown runs."""

    kind: str
    total_sec: float
    remaining_sec: float
