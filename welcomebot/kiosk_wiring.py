"""Composition root for the kiosk dialogue and LM Studio client."""

import random
import time

import httpx

from welcomebot.dialogue_session import DialogueSession
from welcomebot.flow_loader import load_flow
from welcomebot.guide_draw import GuideDraw
from welcomebot.kiosk_dialogue import KioskDialogue
from welcomebot.kiosk_resources import KioskResources
from welcomebot.llm_runtime_loader import load_llm_runtime
from welcomebot.llm_settings import LlmSettings
from welcomebot.lmstudio_client import LmStudioClient
from welcomebot.lmstudio_health import LmStudioHealth
from welcomebot.personas_loader import load_personas
from welcomebot.prompt_book import PromptBook
from welcomebot.repo_paths import config_path
from welcomebot.stand_catalog_text import stands_by_index, stands_for_prompt
from welcomebot.step_json_parser import check_schema_contract
from welcomebot.stand_profiler import StandProfiler
from welcomebot.stands_loader import load_stands


def open_kiosk() -> KioskResources:
    """Wire files, the LM Studio client, and one visitor session."""
    flow = load_flow(config_path("flow.yaml"))
    runtime = load_llm_runtime(config_path("llm/runtime.yaml"))
    llm = LlmSettings.from_env()
    stands = load_stands(config_path("stands.yaml"))
    personas = load_personas(config_path("personas.yaml"))
    prompts = PromptBook(config_path("prompts"))
    schema_text = config_path("llm/response_schema.json").read_text(encoding="utf-8")
    check_schema_contract(schema_text, max_choices=flow.choice_slots - 1)
    probe_schema = config_path("llm/probe_schema.json").read_text(encoding="utf-8")
    profile_schema = config_path("llm/profile_schema.json").read_text(encoding="utf-8")
    client = LmStudioClient(
        llm,
        runtime,
        httpx.AsyncClient(
            timeout=httpx.Timeout(
                runtime.request_timeout_sec,
                connect=runtime.connect_timeout_sec,
            )
        ),
    )
    health = LmStudioHealth(
        client,
        runtime,
        flow,
        llm.model,
        prompts.render("probe_system.md", {}),
        prompts.render("probe_user.md", {}),
        probe_schema,
    )
    stands_text = stands_for_prompt(stands)
    session = DialogueSession(
        flow,
        GuideDraw(personas, random.Random()),
        {stand.index for stand in stands},
    )
    session.begin_setup(time.monotonic())
    dialogue = KioskDialogue(
        session=session,
        flow=flow,
        runtime=runtime,
        prompts=prompts,
        schema_text=schema_text,
        stands_text=stands_text,
        stands_by_index=stands_by_index(stands),
        client=client,
        health=health,
    )
    profiler = StandProfiler(client, runtime, prompts, profile_schema, stands_text)
    return KioskResources(
        dialogue=dialogue,
        health=health,
        client=client,
        profiler=profiler,
        flow=flow,
    )
