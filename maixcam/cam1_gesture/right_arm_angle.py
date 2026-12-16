"""Angle of the person's right arm against the horizon."""

import math

from arm_angle_sample import ArmAngleSample
from keypoint_visibility import keypoint_visible
from landmark_point import LandmarkPoint


class RightArmAngle:
    """Person's right arm is keypoints 6, 8 and 10 (image-left when facing)."""

    _SHOULDER = 6
    _ELBOW = 8
    _WRIST = 10

    def measure(self, points: list[LandmarkPoint]) -> ArmAngleSample:
        """0° is horizontal to image-left, positive is up, clamped to ±90°."""
        if not self._chain_visible(points):
            return ArmAngleSample(arm_visible=False, angle_deg=0.0)
        shoulder = points[self._SHOULDER]
        wrist = points[self._WRIST]
        dx = shoulder.x - wrist.x
        dy = shoulder.y - wrist.y
        angle = math.degrees(math.atan2(dy, dx))
        if angle > 90.0:
            angle = 90.0
        elif angle < -90.0:
            angle = -90.0
        return ArmAngleSample(arm_visible=True, angle_deg=angle)

    def _chain_visible(self, points: list[LandmarkPoint]) -> bool:
        return (
            keypoint_visible(points, self._SHOULDER)
            and keypoint_visible(points, self._ELBOW)
            and keypoint_visible(points, self._WRIST)
        )
