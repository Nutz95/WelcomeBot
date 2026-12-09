"""One exhibition stand from config."""

from dataclasses import dataclass

from welcomebot.map_pin import MapPin


@dataclass(frozen=True)
class StandRecord:
    """Typed stand entry used by filtering, LLM prompts, and the floorplan UI."""

    id: str
    index: int
    title: str
    short_pitch: str
    tags: list[str]
    subjects: list[str]
    activities: list[str]
    map_pin: MapPin
