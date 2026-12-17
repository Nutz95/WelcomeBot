"""Stand strategy retries when the completion is cut off or arrives late."""

import asyncio
from dataclasses import replace

import pytest

from tests.fakes.fake_briefing_sink import FakeBriefingSink
from tests.fakes.fake_llm_client import FakeLlmClient
from welcomebot.llm_runtime_loader import load_llm_runtime
from welcomebot.llm_timeout import LlmTimeout
from welcomebot.profile_error import ProfileError
from welcomebot.prompt_book import PromptBook
from welcomebot.repo_paths import config_path
from welcomebot.stand_profiler import StandProfiler


def test_profile_raises_the_budget_until_the_json_fits() -> None:
    runtime = load_llm_runtime(config_path("llm/runtime.yaml"))
    client = FakeLlmClient(
        ["{}", "{}", '{"briefing":"Familles, traits, analogies."}'],
        ["length", "length", "stop"],
    )
    sink = FakeBriefingSink()
    profiler = StandProfiler(
        client,
        replace(runtime, profile_max_tokens=100, profile_token_step=100, profile_token_cap=300),
        PromptBook(config_path("prompts")),
        config_path("llm/profile_schema.json").read_text(encoding="utf-8"),
        "0 | Cuisine",
    )
    asyncio.run(profiler.load_into(sink))
    assert sink.opened
    assert "Familles" in sink.briefing
    assert client.max_tokens == [100, 200, 300]


def test_profile_stops_when_every_attempt_is_truncated() -> None:
    runtime = load_llm_runtime(config_path("llm/runtime.yaml"))
    client = FakeLlmClient(["{}", "{}"], ["length", "length"])
    profiler = StandProfiler(
        client,
        replace(runtime, profile_max_tokens=100, profile_token_step=100, profile_token_cap=200),
        PromptBook(config_path("prompts")),
        config_path("llm/profile_schema.json").read_text(encoding="utf-8"),
        "0 | Cuisine",
    )
    with pytest.raises(ProfileError):
        asyncio.run(profiler.load_into(FakeBriefingSink()))


def test_profile_waits_again_when_the_model_answers_late() -> None:
    runtime = load_llm_runtime(config_path("llm/runtime.yaml"))
    client = FakeLlmClient(
        ['{"briefing":"Familles, traits, analogies."}'],
        faults=[LlmTimeout("late")],
    )
    sink = FakeBriefingSink()
    profiler = StandProfiler(
        client,
        replace(runtime, profile_max_tokens=100, profile_token_step=100, profile_token_cap=100),
        PromptBook(config_path("prompts")),
        config_path("llm/profile_schema.json").read_text(encoding="utf-8"),
        "0 | Cuisine",
    )
    asyncio.run(profiler.load_into(sink))
    assert sink.opened
    assert client.timeouts == [runtime.profile_request_timeout_sec, runtime.profile_request_timeout_sec]
    assert client.max_tokens == [100, 100]
