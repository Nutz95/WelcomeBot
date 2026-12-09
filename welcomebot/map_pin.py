"""Normalized floorplan pin coordinates."""

from dataclasses import dataclass


@dataclass(frozen=True)
class MapPin:
    """Point on the salon floorplan in normalized 0..1 coordinates."""

    x: float
    y: float
