"""Typed pose telemetry published to MQTT."""

from dataclasses import asdict, dataclass, field
import json

from landmark_point import LandmarkPoint
from pose_sample import PoseSample


@dataclass(frozen=True)
class PoseEvent:
    """One body-pose sample for the WelcomeBot host (syncable to MJPEG)."""

    confidence: float
    landmarks: list[LandmarkPoint] = field(default_factory=list)
    frame_id: int = 0
    ts_ms: int = 0
    frame_width: int = 0
    frame_height: int = 0
    arm_visible: bool = False
    arm_angle_deg: float = 0.0
    kind: str = "pose"
    source: str = "maixcam"

    def __post_init__(self) -> None:
        """Freeze a copy of the landmarks list."""
        object.__setattr__(self, "landmarks", list(self.landmarks))

    @staticmethod
    def from_sample(sample: PoseSample) -> "PoseEvent":
        """Build a publishable event from a camera sample."""
        return PoseEvent(
            confidence=sample.confidence,
            landmarks=sample.landmarks,
            frame_id=sample.frame_id,
            ts_ms=sample.ts_ms,
            frame_width=sample.frame_width,
            frame_height=sample.frame_height,
            arm_visible=sample.arm_visible,
            arm_angle_deg=sample.arm_angle_deg,
        )

    def to_json(self) -> str:
        """Serialize as a compact JSON object for MQTT payloads."""
        return json.dumps(asdict(self), separators=(",", ":"))
