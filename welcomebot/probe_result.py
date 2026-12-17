"""Read the health-probe ok flag out of model text. Never raises."""

from welcomebot.json_extract_error import JsonExtractError
from welcomebot.json_text import read_json_object


def probe_accepted(raw_text: str) -> bool:
    """True only for a JSON object whose ok field is true."""
    try:
        loaded = read_json_object(raw_text)
    except JsonExtractError:
        return False
    return loaded.get("ok") is True
