"""One image-space keypoint for UI overlays (wire twin of the device type)."""

from dataclasses import dataclass


@dataclass(frozen=True)
class LandmarkPoint:
    """Pixel coordinates; z is relative depth when the camera provides it."""

    x: float
    y: float
    z: float
