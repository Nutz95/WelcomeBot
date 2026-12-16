"""Port for body-pose sampling backends."""

from typing import Protocol

from pose_sample import PoseSample


class PoseSourcePort(Protocol):
    """Abstraction over Maix pose HAL sources."""

    def read(self) -> PoseSample | None:
        """Return the latest pose sample."""
