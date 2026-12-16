"""Largest facing skeleton selection."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "maixcam" / "cam1_gesture"))

from landmark_point import LandmarkPoint
from largest_facing_pose import LargestFacingPose
from pose_body import PoseBody
from pose_point_parser import PosePointParser


def _body(area: float, visible: list[int]) -> PoseBody:
    raw: list[int] = []
    for index in range(17):
        if index in visible:
            raw.extend((10 + index, 20))
        else:
            raw.extend((-1, -1))
    return PoseBody(
        area=area,
        score=0.9,
        points=PosePointParser().parse(raw),
        raw_points=raw,
    )


def test_parser_pads_to_seventeen() -> None:
    points = PosePointParser().parse([1, 2, 3, 4])
    assert len(points) == 17
    assert points[0] == LandmarkPoint(x=1.0, y=2.0, z=0.0)
    assert points[2].x == -1.0


def test_picks_largest_body_facing_the_camera() -> None:
    side_on = _body(500.0, [6, 8, 10])
    small_face = _body(100.0, [0, 5, 6])
    large_face = _body(200.0, [0, 5, 6, 10])
    chosen = LargestFacingPose().pick([side_on, small_face, large_face])
    assert chosen is large_face


def test_none_when_nobody_faces_the_camera() -> None:
    assert LargestFacingPose().pick([_body(400.0, [11, 12])]) is None
