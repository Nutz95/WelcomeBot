"""Read the stand-analysis briefing out of model JSON."""

from welcomebot.json_extract_error import JsonExtractError
from welcomebot.json_text import read_json_object
from welcomebot.step_parse_error import StepParseError


def parse_stand_briefing(raw_text: str) -> str:
    """Return the non-empty briefing field."""
    try:
        loaded = read_json_object(raw_text)
    except JsonExtractError as error:
        raise StepParseError(str(error)) from error
    briefing = loaded.get("briefing")
    if not isinstance(briefing, str) or briefing.strip() == "":
        raise StepParseError("briefing must be a non-empty string")
    return briefing.strip()
