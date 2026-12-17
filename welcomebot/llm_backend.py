"""Port for everything the health poller needs from LM Studio."""

from typing import Protocol

from welcomebot.llm_completer import LlmCompleter


class LlmBackend(LlmCompleter, Protocol):
    """Completions, plus the native model list and a busy flag."""

    async def fetch_models(self) -> str:
        """Return the native model-list payload."""

    def busy(self) -> bool:
        """True while a chat request is still open."""
