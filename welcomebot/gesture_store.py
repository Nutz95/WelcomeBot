"""Thread-safe holder for the latest MQTT pose sample."""

import threading
import time

from welcomebot.gesture_snapshot import GestureSnapshot
from welcomebot.landmark_point import LandmarkPoint


class GestureStore:
    """Remember the most recent pose / landmarks for the web UI."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._latest: GestureSnapshot | None = None

    def update(
        self,
        *,
        kind: str,
        confidence: float,
        frame_id: int = 0,
        ts_ms: int = 0,
        frame_width: int = 0,
        frame_height: int = 0,
        arm_visible: bool = False,
        arm_angle_deg: float = 0.0,
        landmarks: list[LandmarkPoint] | None = None,
    ) -> None:
        """Replace the stored pose with a new sample."""
        points = list(landmarks) if landmarks is not None else []
        snapshot = GestureSnapshot(
            kind=kind,
            confidence=confidence,
            updated_at_monotonic=time.monotonic(),
            frame_id=frame_id,
            ts_ms=ts_ms,
            frame_width=frame_width,
            frame_height=frame_height,
            arm_visible=arm_visible,
            arm_angle_deg=arm_angle_deg,
            landmarks=points,
        )
        with self._lock:
            self._latest = snapshot

    def latest(self) -> GestureSnapshot | None:
        """Return the current pose or None before the first event."""
        with self._lock:
            return self._latest
