"""Expected LM Studio load and request knobs."""

from dataclasses import dataclass


@dataclass(frozen=True)
class LlmRuntimeExpectations:
    """Context size, reasoning effort, and token budgets from config."""

    context_tokens: int
    reasoning_effort: str
    profile_reasoning_effort: str
    temperature: float
    chat_max_tokens: int
    probe_max_tokens: int
    profile_max_tokens: int
    profile_token_step: int
    profile_token_cap: int
    schema_name: str
    probe_schema_name: str
    profile_schema_name: str
    models_interval_sec: float
    probe_interval_sec: float
    probe_retry_sec: float
    request_timeout_sec: float
    profile_request_timeout_sec: float
    connect_timeout_sec: float
