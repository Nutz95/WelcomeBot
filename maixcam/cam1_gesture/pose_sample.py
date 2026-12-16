"""Latest body-pose sample from the camera pipeline."""

from dataclasses import dataclass, field

from landmark_point import LandmarkPoint


@dataclass(frozen=True)
class PoseSample:
    """One facing skeleton: keypoints, arm angle, and frame sync."""

    confidence: float
    landmarks: list[LandmarkPoint] = field(default_factory=list)
    frame_id: int = 0
    ts_ms: int = 0
    frame_width: int = 0
    frame_height: int = 0
    arm_visible: bool = False
    arm_angle_deg: float = 0.0

    def __post_init__(self) -> None:
        """Freeze a copy of the landmarks list."""
        object.__setattr__(self, "landmarks", list(self.landmarks))
