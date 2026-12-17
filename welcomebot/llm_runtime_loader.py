"""Load expected LM Studio runtime knobs from YAML.

Token budgets stay high enough that low reasoning still leaves room for the JSON.
"""

from pathlib import Path
from typing import cast

import yaml

from welcomebot.llm_runtime_expectations import LlmRuntimeExpectations
from welcomebot.yaml_fields import YamlMap, yaml_float, yaml_int, yaml_str

_SUPPORTED_EFFORTS = frozenset({"none", "minimal", "low", "medium", "high", "xhigh"})


def load_llm_runtime(path: Path) -> LlmRuntimeExpectations:
    """Load config/llm/runtime.yaml. Efforts must be values LM Studio accepts."""
    raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        raise ValueError(f"llm runtime config must be a mapping: {path}")
    item = cast(YamlMap, raw)
    context_tokens = yaml_int(item, "context_tokens")
    if context_tokens < 1024:
        raise ValueError("context_tokens is too small")
    profile_max_tokens = yaml_int(item, "profile_max_tokens")
    profile_token_step = yaml_int(item, "profile_token_step")
    profile_token_cap = yaml_int(item, "profile_token_cap")
    if profile_token_step < 1 or profile_token_cap < profile_max_tokens:
        raise ValueError("profile token budget is inconsistent")
    return LlmRuntimeExpectations(
        context_tokens=context_tokens,
        reasoning_effort=_effort(item, "reasoning_effort"),
        profile_reasoning_effort=_effort(item, "profile_reasoning_effort"),
        temperature=yaml_float(item, "temperature"),
        chat_max_tokens=yaml_int(item, "chat_max_tokens"),
        probe_max_tokens=yaml_int(item, "probe_max_tokens"),
        profile_max_tokens=profile_max_tokens,
        profile_token_step=profile_token_step,
        profile_token_cap=profile_token_cap,
        schema_name=yaml_str(item, "schema_name"),
        probe_schema_name=yaml_str(item, "probe_schema_name"),
        profile_schema_name=yaml_str(item, "profile_schema_name"),
        models_interval_sec=yaml_float(item, "models_interval_sec"),
        probe_interval_sec=yaml_float(item, "probe_interval_sec"),
        probe_retry_sec=yaml_float(item, "probe_retry_sec"),
        request_timeout_sec=yaml_float(item, "request_timeout_sec"),
        profile_request_timeout_sec=yaml_float(item, "profile_request_timeout_sec"),
        connect_timeout_sec=yaml_float(item, "connect_timeout_sec"),
    )


def _effort(item: YamlMap, key: str) -> str:
    effort = yaml_str(item, key).strip().lower()
    if effort not in _SUPPORTED_EFFORTS:
        raise ValueError(f"{key} must be one of: {', '.join(sorted(_SUPPORTED_EFFORTS))}")
    return effort
