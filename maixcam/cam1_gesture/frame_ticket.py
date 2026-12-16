"""Identity of one captured/streamed camera frame."""

from dataclasses import dataclass


@dataclass(frozen=True)
class FrameTicket:
    """Monotonic frame id + wall-clock ms used to sync MQTT with MJPEG."""

    frame_id: int
    ts_ms: int
    width: int
    height: int
