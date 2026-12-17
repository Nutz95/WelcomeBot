"""Discrete lamp states for the LM Studio link."""

from enum import Enum


class LlmLamp(str, Enum):
    """What the small status light is allowed to show."""

    off = "off"
    ok = "ok"
    busy = "busy"
    warn = "warn"
