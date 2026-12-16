"""Pose MQTT payload serialization."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "maixcam" / "cam1_gesture"))

from landmark_point import LandmarkPoint
from pose_event import PoseEvent
from pose_sample import PoseSample


def test_pose_event_json_is_kind_pose() -> None:
    event = PoseEvent(confidence=0.9)
    raw = event.to_json()
    assert '"kind":"pose"' in raw
    assert '"confidence":0.9' in raw
    assert "digit" not in raw
    assert "hand_label" not in raw


def test_pose_event_from_sample_includes_arm_and_landmarks() -> None:
    sample = PoseSample(
        confidence=0.8,
        landmarks=[LandmarkPoint(x=1.0, y=2.0, z=0.5)],
        frame_id=42,
        ts_ms=1_700_000_000_000,
        frame_width=320,
        frame_height=224,
        arm_visible=True,
        arm_angle_deg=45.0,
    )
    raw = PoseEvent.from_sample(sample).to_json()
    assert '"arm_visible":true' in raw
    assert '"arm_angle_deg":45.0' in raw
    assert '"landmarks":[{"x":1.0,"y":2.0,"z":0.5}]' in raw
    assert '"frame_id":42' in raw
    assert '"ts_ms":1700000000000' in raw
