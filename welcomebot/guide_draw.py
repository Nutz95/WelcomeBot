"""Shuffle the curated guides for each visit."""

import random

from welcomebot.persona_pair import PersonaPair


class GuideDraw:
    """Shuffles the persona catalog. The deck decides how many are shown."""

    def __init__(self, personas: list[PersonaPair], rng: random.Random) -> None:
        self._personas = list(personas)
        self._rng = rng

    def offer(self) -> list[PersonaPair]:
        """Return the whole catalog in a fresh random order."""
        pool = list(self._personas)
        self._rng.shuffle(pool)
        return pool

    def voice_for(self, alias: str) -> str:
        """Return the personality line shown for this guide alias."""
        for persona in self._personas:
            if persona.alias == alias:
                return persona.voice
        return ""
