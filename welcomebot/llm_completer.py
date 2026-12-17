"""Port for one structured chat completion."""

from typing import Protocol

from welcomebot.llm_completion import LlmCompletion


class LlmCompleter(Protocol):
    """Ask the model for text. Callers parse JSON themselves."""

    async def complete(
        self,
        *,
        system: str,
        user: str,
        schema_text: str,
        schema_name: str,
        max_tokens: int,
        reasoning_effort: str = "",
        timeout_sec: float,
    ) -> LlmCompletion:
        """Return assistant content and finish reason. Empty effort uses the runtime default."""
