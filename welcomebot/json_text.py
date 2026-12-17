"""Pull a JSON object out of model text, dropping thinking traces."""

import json
import re

from welcomebot.json_extract_error import JsonExtractError

_THINKING = re.compile(r"<think>.*?</think>", re.DOTALL | re.IGNORECASE)
_FENCE = re.compile(r"```(?:json)?\s*(.*?)```", re.DOTALL | re.IGNORECASE)


def extract_json_text(raw: str) -> str:
    """Return the JSON object, ignoring think tags and markdown fences."""
    stripped = _THINKING.sub("", raw).strip()
    fenced = _FENCE.search(stripped)
    if fenced is not None:
        stripped = fenced.group(1).strip()
    start = stripped.find("{")
    end = stripped.rfind("}")
    if start < 0 or end <= start:
        raise JsonExtractError("no json object in model text")
    return stripped[start : end + 1]


def read_json_object(raw_text: str) -> dict[str, str]:
    """Return the JSON object. Raises JsonExtractError when the text is not one."""
    try:
        loaded = json.loads(extract_json_text(raw_text))
    except json.JSONDecodeError as error:
        raise JsonExtractError("model text is not valid json") from error
    if not isinstance(loaded, dict):
        raise JsonExtractError("model text must be an object")
    return loaded
