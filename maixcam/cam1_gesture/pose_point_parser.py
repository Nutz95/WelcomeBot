"""Turn a flat pose buffer into 17 image points."""

from landmark_point import LandmarkPoint


class PosePointParser:
    """COCO-17 keypoints as x,y pairs. Missing joints stay at -1."""

    _EXPECTED = 17

    def parse(self, raw: list[int]) -> list[LandmarkPoint]:
        """Read pairs and pad until there are 17 points."""
        points: list[LandmarkPoint] = []
        pair_count = len(raw) // 2
        for index in range(self._EXPECTED):
            if index < pair_count:
                x = raw[index * 2]
                y = raw[index * 2 + 1]
            else:
                x = -1
                y = -1
            points.append(LandmarkPoint(x=x, y=y, z=0.0))
        return points
