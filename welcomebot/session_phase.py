"""Phases of one visitor session."""

from enum import Enum


class SessionPhase(str, Enum):
    """Where the kiosk is inside the visit."""

    preparing = "preparing"
    setup_error = "setup_error"
    guide = "guide"
    thinking = "thinking"
    ask = "ask"
    finish = "finish"
    error = "error"
