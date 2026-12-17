"""In-memory completer that replays scripted assistant texts."""

from welcomebot.llm_completion import LlmCompletion
from welcomebot.llm_response_error import LlmResponseError


class FakeLlmClient:
    """Return queued replies and record the user prompt of each call."""

    def __init__(
        self,
        replies: list[str],
        finishes: list[str] | None = None,
        faults: list[BaseException] | None = None,
    ) -> None:
        self._replies = list(replies)
        self._finishes = list(finishes or [])
        self._faults = list(faults or [])
        self.calls: list[str] = []
        self.max_tokens: list[int] = []
        self.timeouts: list[float] = []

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
        """Pop the next scripted reply, or raise a queued fault first."""
        self.calls.append(user)
        self.max_tokens.append(max_tokens)
        self.timeouts.append(timeout_sec)
        if self._faults:
            raise self._faults.pop(0)
        if not self._replies:
            raise LlmResponseError("no scripted reply")
        _ = (system, schema_text, schema_name, reasoning_effort)
        finish = self._finishes.pop(0) if self._finishes else "stop"
        return LlmCompletion(content=self._replies.pop(0), finish_reason=finish)
