"""One answer choice parsed from model JSON."""

from dataclasses import dataclass


@dataclass(frozen=True)
class ParsedChoice:
    """Id and label as the model wrote them, before the reset chip is added."""

    id: str
    label: str
