"""Why a gauge chip is on screen."""

from enum import Enum


class ChoiceKind(str, Enum):
    """Guide pick, model answer, retry, or the reserved reset chip."""

    guide = "guide"
    answer = "answer"
    retry = "retry"
    reset = "reset"
