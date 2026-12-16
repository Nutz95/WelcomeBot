"""JSON shape returned by GET /api/gesture."""

from typing import TypedDict

from welcomebot.landmark_mqtt_point import LandmarkMqttPoint


class GestureApiPayload(TypedDict):
    """Pose poll payload; landmarks may be empty when unchanged."""

    kind: str
    confidence: float
    frame_id: int
    ts_ms: int
    frame_width: int
    frame_height: int
    arm_visible: bool
    arm_angle_deg: float
    unchanged: bool
    landmarks: list[LandmarkMqttPoint]
