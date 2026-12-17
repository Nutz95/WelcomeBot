"""Editable flow and LLM runtime files load with the reset slot reserved."""

import os
from pathlib import Path

import pytest

from welcomebot.flow_loader import load_flow
from welcomebot.llm_runtime_loader import load_llm_runtime
from welcomebot.repo_paths import config_path


def test_shipped_flow_reserves_the_last_slot() -> None:
    flow = load_flow(config_path("flow.yaml"))
    assert flow.choice_slots == 4
    assert flow.guides_offered == 3
    assert flow.reset_choice_label == "On recommence"
    assert "pédales" in flow.error_title
    assert len(flow.thinking_hints) >= 10
    override = os.environ.get("WELCOMEBOT_IDLE_TIMEOUT_SEC", "").strip()
    expected = float(override) if override else 45.0
    assert flow.session_idle_sec == expected


def test_shipped_runtime_disables_dialogue_reasoning_at_32k() -> None:
    runtime = load_llm_runtime(config_path("llm/runtime.yaml"))
    assert runtime.context_tokens == 32000
    assert runtime.reasoning_effort == "none"
    assert runtime.profile_reasoning_effort != "none"


def test_runtime_rejects_unknown_reasoning_effort(tmp_path: Path) -> None:
    path = tmp_path / "runtime.yaml"
    path.write_text(
        "\n".join([
            "context_tokens: 32000",
            "reasoning_effort: disabled",
            "profile_reasoning_effort: medium",
            "temperature: 0.4",
            "chat_max_tokens: 100",
            "probe_max_tokens: 20",
            "profile_max_tokens: 500",
            "profile_token_step: 200",
            "profile_token_cap: 800",
            "schema_name: dialogue_step",
            "probe_schema_name: health_probe",
            "profile_schema_name: stand_profile",
            "models_interval_sec: 3",
            "probe_interval_sec: 60",
            "probe_retry_sec: 15",
            "request_timeout_sec: 120",
            "profile_request_timeout_sec: 360",
            "connect_timeout_sec: 3",
        ]),
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="reasoning_effort"):
        load_llm_runtime(path)
