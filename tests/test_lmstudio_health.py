"""Health checks read the loaded model and survive bad probe text."""

import asyncio

from tests.fakes.fake_llm_backend import FakeLlmBackend
from welcomebot.flow_loader import load_flow
from welcomebot.llm_lamp import LlmLamp
from welcomebot.llm_runtime_loader import load_llm_runtime
from welcomebot.lmstudio_health import LmStudioHealth
from welcomebot.repo_paths import config_path

_MODELS = (
    '{"data":[{"id":"guide","state":"loaded",'
    '"loaded_context_length":64000}]}'
)


def _health(replies: list[str]) -> LmStudioHealth:
    runtime = load_llm_runtime(config_path("llm/runtime.yaml"))
    flow = load_flow(config_path("flow.yaml"))
    return LmStudioHealth(
        FakeLlmBackend(_MODELS, replies),
        runtime,
        flow,
        "guide",
        "system",
        "user",
        "{}",
    )


def test_health_ok_when_model_loaded_and_probe_answers_json() -> None:
    health = _health(['{"ok": true}'])
    asyncio.run(health.refresh())
    snap = health.snapshot()
    assert snap.lamp == LlmLamp.ok
    assert snap.server_up
    assert "64000" in snap.detail


def test_health_survives_garbage_probe_text() -> None:
    health = _health(["{garbage}"])
    asyncio.run(health.refresh())
    snap = health.snapshot()
    assert snap.lamp == LlmLamp.warn
    assert snap.server_up
    asyncio.run(health.refresh())
    assert health.snapshot().server_up
