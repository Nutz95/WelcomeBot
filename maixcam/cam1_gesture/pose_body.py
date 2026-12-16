"""One person found by the pose model."""

from dataclasses import dataclass, field

from landmark_point import LandmarkPoint


@dataclass(frozen=True)
class PoseBody:
    """Box area, score, 17 keypoints, and the raw point list for drawing."""

    area: float
    score: float
    points: list[LandmarkPoint] = field(default_factory=list)
    raw_points: list[int] = field(default_factory=list)

    def __post_init__(self) -> None:
        """Freeze copies of the keypoint lists."""
        object.__setattr__(self, "points", list(self.points))
        object.__setattr__(self, "raw_points", list(self.raw_points))
