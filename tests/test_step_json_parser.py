"""Structured step text keeps the JSON and drops thinking traces."""

import pytest

from welcomebot.stand_profile_text import parse_stand_briefing
from welcomebot.probe_result import probe_accepted
from welcomebot.step_json_parser import parse_step
from welcomebot.step_parse_error import StepParseError


def test_parse_step_strips_think_tags_and_fences() -> None:
    raw = """
    <think>Je réfléchis au stand.</think>
    ```json
    {"kind":"ask","prompt":"Tu préfères quoi ?","choices":[{"id":"feu","label":"Le feu"}],"stand_indexes":[]}
    ```
    """
    step = parse_step(raw, max_choices=3, max_label_chars=42)
    assert step.kind == "ask"
    assert step.prompt == "Tu préfères quoi ?"
    assert step.choices[0].label == "Le feu"
    assert step.stand_indexes == []


def test_parse_step_rejects_plain_prose() -> None:
    with pytest.raises(StepParseError):
        parse_step("Voici une question sans json", max_choices=3, max_label_chars=42)


def test_profile_briefing_is_extracted() -> None:
    assert parse_stand_briefing('{"briefing":"Familles et stratégie."}') == "Familles et stratégie."
    with pytest.raises(StepParseError):
        parse_stand_briefing('{"briefing":"  "}')


def test_probe_accepts_ok_flag() -> None:
    assert probe_accepted('{"ok": true}')
    assert not probe_accepted('{"ok": false}')
