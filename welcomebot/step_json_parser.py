"""Parse a model step from text against the one step contract."""

import json

from welcomebot.json_extract_error import JsonExtractError
from welcomebot.json_text import read_json_object
from welcomebot.parsed_choice import ParsedChoice
from welcomebot.parsed_step import ParsedStep
from welcomebot.step_kind import StepKind
from welcomebot.step_parse_error import StepParseError


def parse_step(raw_text: str, *, max_choices: int, max_label_chars: int) -> ParsedStep:
    """Parse kind, prompt, choices, and stand indexes with flow limits."""
    try:
        loaded = read_json_object(raw_text)
    except JsonExtractError as error:
        raise StepParseError(str(error)) from error
    kind = _kind(loaded)
    choices = _choices(loaded.get("choices"), max_choices, max_label_chars)
    stand_indexes = _stand_indexes(loaded.get("stand_indexes"))
    try:
        return ParsedStep(
            kind=kind,
            prompt=_text(loaded, "prompt"),
            choices=choices,
            stand_indexes=stand_indexes,
        )
    except ValueError as error:
        raise StepParseError(str(error)) from error


def check_schema_contract(schema_text: str, *, max_choices: int) -> None:
    """Fail at startup when the JSON template disagrees with the flow slots."""
    schema = json.loads(schema_text)
    if not isinstance(schema, dict):
        raise ValueError("response schema must be a JSON object")
    properties = schema.get("properties")
    if not isinstance(properties, dict):
        raise ValueError("response schema has no properties")
    choices = properties.get("choices")
    if not isinstance(choices, dict) or choices.get("maxItems") != max_choices:
        raise ValueError("response schema choices.maxItems must equal choice_slots - 1")


def _kind(loaded: dict[str, str]) -> StepKind:
    raw = loaded.get("kind")
    if raw == StepKind.ask.value:
        return StepKind.ask
    if raw == StepKind.finish.value:
        return StepKind.finish
    raise StepParseError("kind must be ask or finish")


def _text(loaded: dict[str, str], key: str) -> str:
    value = loaded.get(key)
    if not isinstance(value, str) or value.strip() == "":
        raise StepParseError(f"missing string field {key}")
    return value.strip()


def _choices(
    raw: list[ParsedChoice] | None,
    max_choices: int,
    max_label_chars: int,
) -> list[ParsedChoice]:
    if not isinstance(raw, list):
        raise StepParseError("choices must be a list")
    if len(raw) > max_choices:
        raise StepParseError(f"choices must contain at most {max_choices} items")
    result: list[ParsedChoice] = []
    for item in raw:
        if not isinstance(item, dict):
            raise StepParseError("each choice must be an object")
        choice_id = item.get("id")
        label = item.get("label")
        if not isinstance(choice_id, str) or choice_id.strip() == "":
            raise StepParseError("choice id must be a string")
        if not isinstance(label, str) or label.strip() == "":
            raise StepParseError("choice label must be a string")
        if len(label.strip()) > max_label_chars:
            raise StepParseError("choice label is too long for a chip")
        result.append(ParsedChoice(id=choice_id.strip(), label=label.strip()))
    return result


def _stand_indexes(raw: list[int] | None) -> list[int]:
    if not isinstance(raw, list):
        raise StepParseError("stand_indexes must be a list")
    result: list[int] = []
    for item in raw:
        if isinstance(item, bool) or not isinstance(item, int):
            raise StepParseError("stand index must be an integer")
        result.append(item)
    return result
