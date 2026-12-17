"""JSON view of the kiosk session plus the LLM lamp."""

import json
from dataclasses import dataclass

from welcomebot.llm_lamp import LlmLamp
from welcomebot.offered_choice import OfferedChoice
from welcomebot.session_view_state import SessionViewState
from welcomebot.stand_pin_view import StandPinView


@dataclass(frozen=True)
class SessionSnapshot:
    """The screen view plus pins, lamp, and the three flow labels."""

    view: SessionViewState
    timeout_reading_label: str
    timeout_idle_label: str
    finish_map_label: str
    stand_pins: list[StandPinView]
    lamp: LlmLamp
    lamp_detail: str

    def __post_init__(self) -> None:
        object.__setattr__(self, "stand_pins", list(self.stand_pins))

    def to_json(self) -> str:
        """Encode the poll payload. Chips stay one list; the gauge derives its span."""
        view = self.view
        payload = {
            "revision": view.revision,
            "phase": view.phase.value,
            "eyebrow": view.eyebrow,
            "title": view.title,
            "hints": view.hints,
            "choices": [_choice_json(choice) for choice in view.choices],
            "advice": view.advice,
            "reset_ready": view.reset_ready,
            "input_enabled": view.input_enabled,
            "timeout_kind": view.timeout_kind,
            "timeout_total_sec": view.timeout_total_sec,
            "timeout_remaining_sec": view.timeout_remaining_sec,
            "timeout_reading_label": self.timeout_reading_label,
            "timeout_idle_label": self.timeout_idle_label,
            "finish_map_label": self.finish_map_label,
            "history": [
                {"prompt": turn.prompt, "choice_label": turn.choice_label}
                for turn in view.history
            ],
            "stand_pins": [
                {"index": pin.index, "title": pin.title, "x": pin.x, "y": pin.y}
                for pin in self.stand_pins
            ],
            "busy": view.busy,
            "guide_avatar": view.guide_avatar,
            "guide_motion": view.guide_motion,
            "guide_zone": view.guide_zone,
            "lamp": self.lamp.value,
            "lamp_detail": self.lamp_detail,
        }
        return json.dumps(payload, ensure_ascii=False)


def _choice_json(choice: OfferedChoice) -> dict[str, str | int]:
    return {
        "label": choice.label,
        "zone": choice.zone,
        "avatar": choice.avatar,
        "kind": choice.kind.value,
    }
