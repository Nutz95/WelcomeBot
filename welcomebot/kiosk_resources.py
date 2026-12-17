"""Handles created for the single kiosk dialogue."""

from dataclasses import dataclass

from welcomebot.flow_settings import FlowSettings
from welcomebot.kiosk_dialogue import KioskDialogue
from welcomebot.lmstudio_client import LmStudioClient
from welcomebot.lmstudio_health import LmStudioHealth
from welcomebot.stand_profiler import StandProfiler


@dataclass(frozen=True)
class KioskResources:
    """Dialogue, health loop, and the HTTP client they share."""

    dialogue: KioskDialogue
    health: LmStudioHealth
    client: LmStudioClient
    profiler: StandProfiler
    flow: FlowSettings
