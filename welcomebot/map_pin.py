"""Normalized floorplan pin coordinates."""

from dataclasses import dataclass


@dataclass(frozen=True)
class MapPin:
    x: float
    y: float
