"""Helpers for COCO-style keypoint presence."""

from landmark_point import LandmarkPoint


def keypoint_visible(points: list[LandmarkPoint], index: int) -> bool:
    """True when the joint exists and is not marked missing (-1)."""
    if index >= len(points):
        return False
    point = points[index]
    return point.x >= 0.0 and point.y >= 0.0
