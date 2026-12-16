"""Pick the largest skeleton that is facing the camera."""

from keypoint_visibility import keypoint_visible
from landmark_point import LandmarkPoint
from pose_body import PoseBody


class LargestFacingPose:
    """Nose and both shoulders must be visible. Ties go to the bigger box."""

    _NOSE = 0
    _LEFT_SHOULDER = 5
    _RIGHT_SHOULDER = 6

    def pick(self, bodies: list[PoseBody]) -> PoseBody | None:
        """Return the largest facing person, or None."""
        best: PoseBody | None = None
        for body in bodies:
            if not self._facing(body.points):
                continue
            if best is None or body.area > best.area:
                best = body
        return best

    def _facing(self, points: list[LandmarkPoint]) -> bool:
        return (
            keypoint_visible(points, self._NOSE)
            and keypoint_visible(points, self._LEFT_SHOULDER)
            and keypoint_visible(points, self._RIGHT_SHOULDER)
        )
