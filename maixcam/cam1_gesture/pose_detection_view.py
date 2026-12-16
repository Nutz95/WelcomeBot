"""Subset of a Maix pose detection used by the pose backend."""

from typing import Protocol


class PoseDetectionView(Protocol):
    """Box, score, and flat keypoint buffer from nn detect()."""

    x: int
    y: int
    w: int
    h: int
    score: float
    points: list[int]
