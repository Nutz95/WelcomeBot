"""One landmark object as received on the MQTT gesture topic."""

from typing import TypedDict


class LandmarkMqttPoint(TypedDict, total=False):
    """JSON landmark point; z may be omitted by older publishers."""

    x: float
    y: float
    z: float
