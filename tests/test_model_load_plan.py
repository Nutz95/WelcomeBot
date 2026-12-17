"""Startup model plan: keep a good load, unload a short one."""

import json

from welcomebot.model_load_parser import parse_model_load_plan


def test_v0_keeps_a_context_at_least_the_minimum() -> None:
    payload = json.dumps(
        {
            "data": [
                {
                    "id": "qwen",
                    "state": "loaded",
                    "loaded_context_length": 64000,
                }
            ]
        }
    )
    plan = parse_model_load_plan(payload, "qwen", 32000)
    assert plan.already_ready
    assert plan.unload_ids == []


def test_v1_unloads_when_the_loaded_context_is_short() -> None:
    payload = json.dumps(
        {
            "models": [
                {
                    "key": "qwen",
                    "loaded_instances": [
                        {"id": "abc", "config": {"context_length": 4096}},
                    ],
                }
            ]
        }
    )
    plan = parse_model_load_plan(payload, "qwen", 32000)
    assert not plan.already_ready
    assert plan.unload_ids == ["abc"]


def test_v0_without_instance_id_is_not_unloaded() -> None:
    payload = json.dumps(
        {
            "data": [
                {
                    "id": "other",
                    "state": "loaded",
                    "loaded_context_length": 4096,
                }
            ]
        }
    )
    plan = parse_model_load_plan(payload, "qwen", 32000)
    assert not plan.already_ready
    assert plan.unload_ids == []
