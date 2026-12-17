"""One stand position on the finish-screen floorplan."""

from dataclasses import dataclass


@dataclass(frozen=True)
class StandPinView:
    """Index and title from the model answer, x/y normalized 0..1 from stands.yaml."""

    index: int
    title: str
    x: float
    y: float
