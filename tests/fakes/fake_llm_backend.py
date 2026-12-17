"""Scripted LM Studio backend for health checks."""

from welcomebot.llm_completion import LlmCompletion
from welcomebot.llm_response_error import LlmResponseError


class FakeLlmBackend:
    """Serve a canned model list and canned probe replies."""

    def __init__(self, models_payload: str, replies: list[str]) -> None:
        self._models_payload = models_payload
        self._replies = list(replies)

    async def complete(
        self,
        *,
        system: str,
        user: str,
        schema_text: str,
        schema_name: str,
        max_tokens: int,
        reasoning_effort: str = "",
        timeout_sec: float = 0,
    ) -> LlmCompletion:
        """Pop the next scripted probe reply."""
        _ = (system, user, schema_text, schema_name, max_tokens, reasoning_effort, timeout_sec)
        if not self._replies:
            raise LlmResponseError("no scripted reply")
        return LlmCompletion(content=self._replies.pop(0), finish_reason="stop")

    async def fetch_models(self) -> str:
        """Return the canned native model list."""
        return self._models_payload

    def busy(self) -> bool:
        """Never busy: health tests drive refresh directly."""
        return False
