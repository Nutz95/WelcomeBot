"""Pixel rectangle for the on-screen EXIT control."""

from dataclasses import dataclass


@dataclass(frozen=True)
class ExitButtonRect:
    """Hit-test box in camera frame coordinates."""

    x: int
    y: int
    width: int
    height: int
