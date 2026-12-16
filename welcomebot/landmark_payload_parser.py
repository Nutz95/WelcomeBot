"""Parse MQTT landmark arrays into typed points."""

from welcomebot.landmark_mqtt_point import LandmarkMqttPoint
from welcomebot.landmark_point import LandmarkPoint


class LandmarkPayloadParser:
    """Convert JSON landmark list payloads into LandmarkPoint rows."""

    def parse(self, raw: list[LandmarkMqttPoint] | None) -> list[LandmarkPoint]:
        """Parse a JSON landmarks array; ignore malformed entries."""
        if raw is None:
            return []
        points: list[LandmarkPoint] = []
        for item in raw:
            if "x" not in item or "y" not in item:
                continue
            points.append(
                LandmarkPoint(
                    x=float(item["x"]),
                    y=float(item["y"]),
                    z=float(item.get("z", 0.0)),
                )
            )
        return points
