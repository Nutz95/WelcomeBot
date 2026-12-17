"""Editable visitor-flow copy and timing."""

from dataclasses import dataclass


@dataclass(frozen=True)
class FlowSettings:
    """Screen text and timeouts loaded from config/flow.yaml."""

    choice_slots: int
    guides_offered: int
    max_label_chars: int
    session_idle_sec: float
    finish_read_sec: float
    session_poll_ms: int
    preview_mode: str
    reset_choice_id: str
    reset_choice_label: str
    retry_choice_id: str
    retry_choice_label: str
    guide_eyebrow: str
    guide_title: str
    guide_hints: list[str]
    ask_eyebrow: str
    ask_hints: list[str]
    thinking_title: str
    thinking_hints: list[str]
    setup_title: str
    setup_hint: str
    setup_error_title: str
    setup_error_hint: str
    finish_eyebrow: str
    finish_title: str
    finish_reading_hint: str
    finish_ready_hint: str
    finish_map_label: str
    timeout_reading_label: str
    timeout_idle_label: str
    error_title: str
    error_hint: str
    history_empty: str
    history_label: str
    prompt_history_empty: str
    llm_detail_checking: str
    llm_detail_down: str
    llm_detail_not_loaded: str
    llm_detail_bad_json: str
    llm_detail_model_list: str
    llm_detail_context: str
    llm_detail_connected: str

    def __post_init__(self) -> None:
        object.__setattr__(self, "guide_hints", list(self.guide_hints))
        object.__setattr__(self, "ask_hints", list(self.ask_hints))
        object.__setattr__(self, "thinking_hints", list(self.thinking_hints))
