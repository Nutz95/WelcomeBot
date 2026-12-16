"""Latest pose sample observed by the host (from MQTT)."""

from dataclasses import dataclass, field

from welcomebot.landmark_point import LandmarkPoint


@dataclass(frozen=True)
class GestureSnapshot:
    """UI-facing pose state synced to a camera frame id."""

    kind: str
    confidence: float
    updated_at_monotonic: float
    frame_id: int = 0
    ts_ms: int = 0
    frame_width: int = 0
    frame_height: int = 0
    arm_visible: bool = False
    arm_angle_deg: float = 0.0
    landmarks: list[LandmarkPoint] = field(default_factory=list)

    def __post_init__(self) -> None:
        """Freeze a copy of the landmarks list."""
        object.__setattr__(self, "landmarks", list(self.landmarks))
