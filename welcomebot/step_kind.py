"""Kinds of structured step the model may return."""

from enum import Enum


class StepKind(str, Enum):
    """Ask another question, or finish with stand indexes."""

    ask = "ask"
    finish = "finish"
