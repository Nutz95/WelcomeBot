"""Right-arm angle from COCO-17 keypoints."""

import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "maixcam" / "cam1_gesture"))

from pose_point_parser import PosePointParser
from right_arm_angle import RightArmAngle


def _points(overrides: dict[int, tuple[float, float]]):
    raw: list[int] = []
    for _index in range(17):
        raw.extend((-1, -1))
    for index, (x, y) in overrides.items():
        raw[index * 2] = int(x)
        raw[index * 2 + 1] = int(y)
    return PosePointParser().parse(raw)


def test_horizontal_arm_is_zero() -> None:
    points = _points({6: (100.0, 100.0), 8: (70.0, 100.0), 10: (40.0, 100.0)})
    sample = RightArmAngle().measure(points)
    assert sample.arm_visible is True
    assert math.isclose(sample.angle_deg, 0.0, abs_tol=0.01)


def test_raised_arm_is_positive() -> None:
    points = _points({6: (100.0, 100.0), 8: (90.0, 90.0), 10: (80.0, 80.0)})
    sample = RightArmAngle().measure(points)
    assert sample.arm_visible is True
    assert math.isclose(sample.angle_deg, 45.0, abs_tol=0.01)


def test_lowered_arm_is_negative() -> None:
    points = _points({6: (100.0, 100.0), 8: (100.0, 130.0), 10: (100.0, 160.0)})
    sample = RightArmAngle().measure(points)
    assert math.isclose(sample.angle_deg, -90.0, abs_tol=0.01)


def test_missing_wrist_hides_the_arm() -> None:
    points = _points({6: (100.0, 100.0), 8: (70.0, 100.0)})
    sample = RightArmAngle().measure(points)
    assert sample.arm_visible is False
    assert sample.angle_deg == 0.0
