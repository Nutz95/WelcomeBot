"""Fixed health snapshot for dialogue tests."""

from welcomebot.llm_health_snapshot import LlmHealthSnapshot


class FakeLlmHealth:
    """Always return the snapshot given at construction."""

    def __init__(self, snapshot: LlmHealthSnapshot) -> None:
        self._snapshot = snapshot

    def snapshot(self) -> LlmHealthSnapshot:
        """Return the canned health."""
        return self._snapshot
