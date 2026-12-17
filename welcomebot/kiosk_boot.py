"""Startup sequence: align the model once, then build the stand strategy."""

from welcomebot.kiosk_dialogue import KioskDialogue
from welcomebot.kiosk_event import kiosk_event
from welcomebot.llm_response_error import LlmResponseError
from welcomebot.llm_timeout import LlmTimeout
from welcomebot.lmstudio_client import LmStudioClient
from welcomebot.profile_error import ProfileError
from welcomebot.stand_profiler import StandProfiler


async def boot_kiosk(client: LmStudioClient, profiler: StandProfiler, dialogue: KioskDialogue) -> None:
    """Load the right model, then block the salon if the strategy cannot be built."""
    try:
        await client.ensure_loaded()
        await profiler.load_into(dialogue)
    except (ProfileError, LlmTimeout, LlmResponseError, ValueError) as error:
        kiosk_event(f"setup: echec {type(error).__name__}: {error}")
        dialogue.block_for_setup()
