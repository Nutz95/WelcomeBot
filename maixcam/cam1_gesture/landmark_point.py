"""One image-space keypoint (hand or body)."""

from dataclasses import dataclass


@dataclass(frozen=True)
class LandmarkPoint:
    """Pixel coordinates; z is relative depth when the model provides it."""

    x: float
    y: float
    z: float
