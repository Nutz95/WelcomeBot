"""Read a chat payload into content and finish reason."""

import json

from welcomebot.llm_completion import LlmCompletion
from welcomebot.llm_response_error import LlmResponseError


def read_completion(payload: str) -> LlmCompletion:
    """Keep message.content and a real finish_reason. Drop reasoning_content."""
    loaded = json.loads(payload)
    if not isinstance(loaded, dict):
        raise LlmResponseError("chat payload is not an object")
    first = _first_choice(loaded)
    return LlmCompletion(content=_content(first), finish_reason=_finish_reason(first))


def _first_choice(loaded: dict[str, str]) -> dict[str, str]:
    choices = loaded.get("choices")
    if not isinstance(choices, list) or len(choices) == 0:
        raise LlmResponseError("chat payload has no choices")
    first = choices[0]
    if not isinstance(first, dict):
        raise LlmResponseError("chat choice is not an object")
    return first


def _content(choice: dict[str, str]) -> str:
    message = choice.get("message")
    if not isinstance(message, dict):
        raise LlmResponseError("chat message is not an object")
    content = message.get("content")
    if not isinstance(content, str) or content.strip() == "":
        raise LlmResponseError("chat content is empty")
    return content


def _finish_reason(choice: dict[str, str]) -> str:
    reason = choice.get("finish_reason")
    if not isinstance(reason, str) or reason.strip() == "":
        raise LlmResponseError("chat finish_reason is missing")
    return reason
