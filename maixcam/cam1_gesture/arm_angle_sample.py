"""Right-arm angle versus the image horizon."""

from dataclasses import dataclass


@dataclass(frozen=True)
class ArmAngleSample:
    """Whether the camera-left arm is usable, and its angle in degrees."""

    arm_visible: bool
    angle_deg: float
