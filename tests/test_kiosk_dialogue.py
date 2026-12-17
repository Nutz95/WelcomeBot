"""The kiosk asks the model, then shows the parsed step and finish pins."""

import asyncio
import json
import random
import time

from tests.fakes.fake_llm_client import FakeLlmClient
from tests.fakes.fake_llm_health import FakeLlmHealth
from welcomebot.dialogue_session import DialogueSession
from welcomebot.flow_loader import load_flow
from welcomebot.flow_settings import FlowSettings
from welcomebot.guide_draw import GuideDraw
from welcomebot.kiosk_dialogue import KioskDialogue
from welcomebot.llm_health_snapshot import LlmHealthSnapshot
from welcomebot.llm_lamp import LlmLamp
from welcomebot.llm_runtime_loader import load_llm_runtime
from welcomebot.persona_pair import PersonaPair
from welcomebot.prompt_book import PromptBook
from welcomebot.repo_paths import config_path
from welcomebot.stand_catalog_text import stands_by_index, stands_for_prompt
from welcomebot.stands_loader import load_stands


def test_choice_runs_the_model_and_publishes_the_question() -> None:
    asyncio.run(_ask_one_question())


def test_finish_publishes_advice_and_map_pins() -> None:
    asyncio.run(_finish_with_pins())


async def _ask_one_question() -> None:
    dialogue, flow, client = _dialogue([
        '{"kind":"ask","prompt":"Tu aimes quoi ?","choices":['
        '{"id":"feu","label":"Le feu"},'
        '{"id":"code","label":"Le code"},'
        '{"id":"route","label":"La route"}'
        '],"stand_indexes":[]}'
    ])
    waiting = json.loads(await dialogue.choose_json(1))
    assert waiting["phase"] == "thinking"
    assert waiting["lamp"] == "busy"
    await dialogue.wait_for_model()
    shown = json.loads(await dialogue.snapshot_json())
    assert shown["phase"] == "ask"
    assert shown["title"] == "Tu aimes quoi ?"
    assert shown["choices"][-1]["label"] == flow.reset_choice_label
    assert shown["choices"][-1]["kind"] == "reset"
    assert "guide" in client.calls[0]


async def _finish_with_pins() -> None:
    dialogue, flow, _client = _dialogue([
        '{"kind":"finish","prompt":"Va voir la cuisine.","choices":[],"stand_indexes":[0]}'
    ])
    await dialogue.choose_json(1)
    await dialogue.wait_for_model()
    shown = json.loads(await dialogue.snapshot_json())
    stands = load_stands(config_path("stands.yaml"))
    assert shown["phase"] == "finish"
    assert shown["advice"] == "Va voir la cuisine."
    assert shown["timeout_kind"] == "reading"
    assert shown["stand_pins"][0]["index"] == stands[0].index
    assert shown["stand_pins"][0]["title"] == stands[0].title
    assert shown["choices"][-1]["label"] == "On recommence"
    assert shown["choices"][-1]["zone"] == flow.choice_slots


def _dialogue(replies: list[str]) -> tuple[KioskDialogue, FlowSettings, FakeLlmClient]:
    flow = load_flow(config_path("flow.yaml"))
    runtime = load_llm_runtime(config_path("llm/runtime.yaml"))
    stands = load_stands(config_path("stands.yaml"))
    personas = [
        PersonaPair(id="a", alias="Guide A", avatar_label="A", avatar_asset="a.svg", voice="voix a"),
        PersonaPair(id="b", alias="Guide B", avatar_label="B", avatar_asset="b.svg", voice="voix b"),
        PersonaPair(id="c", alias="Guide C", avatar_label="C", avatar_asset="c.svg", voice="voix c"),
    ]
    session = DialogueSession(
        flow,
        GuideDraw(personas, random.Random(2)),
        {stand.index for stand in stands},
    )
    session.start(time.monotonic())
    client = FakeLlmClient(replies)
    dialogue = KioskDialogue(
        session=session,
        flow=flow,
        runtime=runtime,
        prompts=PromptBook(config_path("prompts")),
        schema_text=config_path("llm/response_schema.json").read_text(encoding="utf-8"),
        stands_text=stands_for_prompt(stands),
        stands_by_index=stands_by_index(stands),
        client=client,
        health=FakeLlmHealth(_healthy()),
    )
    return dialogue, flow, client


def _healthy() -> LlmHealthSnapshot:
    return LlmHealthSnapshot(
        lamp=LlmLamp.ok,
        server_up=True,
        detail="Connecté",
    )