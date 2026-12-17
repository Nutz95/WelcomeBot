"""Last known LM Studio health, safe to show in the UI."""

from dataclasses import dataclass

from welcomebot.llm_lamp import LlmLamp


@dataclass(frozen=True)
class LlmHealthSnapshot:
    """Lamp state plus a short human detail for the tooltip."""

    lamp: LlmLamp
    server_up: bool
    detail: str
