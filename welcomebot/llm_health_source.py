"""Port for the latest LM Studio health snapshot."""

from typing import Protocol

from welcomebot.llm_health_snapshot import LlmHealthSnapshot


class LlmHealthSource(Protocol):
    """Read-only view of the last health check."""

    def snapshot(self) -> LlmHealthSnapshot:
        """Return the latest check. Callers do not hit the network here."""
