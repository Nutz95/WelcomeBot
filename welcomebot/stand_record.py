"""One exhibition stand from config."""

from dataclasses import dataclass

from welcomebot.map_pin import MapPin


@dataclass(frozen=True)
class StandRecord:
    id: str
    index: int
    title: str
    short_pitch: str
    tags: list[str]
    subjects: list[str]
    activities: list[str]
    map_pin: MapPin
