"""One kiosk session: arm choices, model steps, and the LLM lamp."""

import asyncio
import time

from welcomebot.flow_settings import FlowSettings
from welcomebot.kiosk_event import kiosk_event
from welcomebot.llm_completer import LlmCompleter
from welcomebot.llm_health_snapshot import LlmHealthSnapshot
from welcomebot.llm_health_source import LlmHealthSource
from welcomebot.llm_lamp import LlmLamp
from welcomebot.llm_response_error import LlmResponseError
from welcomebot.llm_timeout import LlmTimeout
from welcomebot.llm_runtime_expectations import LlmRuntimeExpectations
from welcomebot.prompt_book import PromptBook
from welcomebot.session_snapshot import SessionSnapshot
from welcomebot.step_json_parser import parse_step
from welcomebot.step_parse_error import StepParseError
from welcomebot.dialogue_session import DialogueSession
from welcomebot.stand_pin_view import StandPinView
from welcomebot.stand_record import StandRecord
from welcomebot.turn_view import TurnView


class KioskDialogue:
    """Serializes visitor actions and runs the model off the request path."""

    def __init__(
        self,
        session: DialogueSession,
        flow: FlowSettings,
        runtime: LlmRuntimeExpectations,
        prompts: PromptBook,
        schema_text: str,
        stands_text: str,
        stands_by_index: dict[int, StandRecord],
        client: LlmCompleter,
        health: LlmHealthSource,
    ) -> None:
        self._session = session
        self._flow = flow
        self._runtime = runtime
        self._prompts = prompts
        self._schema_text = schema_text
        self._stands_text = stands_text
        self._stands_by_index = dict(stands_by_index)
        self._client = client
        self._health = health
        self._lock = asyncio.Lock()
        self._task: asyncio.Task[None] | None = None
        self._system = ""

    def set_briefing(self, briefing: str) -> None:
        """Install the stand analysis by rendering the system prompt once."""
        self._system = self._prompts.render(
            "system.md",
            {
                "stands": self._stands_text,
                "response_schema": self._schema_text,
                "stand_briefing": briefing,
                "max_choices": str(self._flow.choice_slots - 1),
                "max_label_chars": str(self._flow.max_label_chars),
            },
        )
        kiosk_event(f"strategie injectee dans le prompt system:\n{briefing}")

    def open_for_visitors(self) -> None:
        """Open the guide screen after a successful stand strategy."""
        self._session.open_for_visitors(time.monotonic())

    def block_for_setup(self) -> None:
        """Stay on the error screen when the strategy is missing."""
        self._session.fail_setup(time.monotonic())

    async def note_activity(self) -> None:
        """Reset the idle clock because an arm is in a valid zone."""
        async with self._lock:
            self._session.note_activity(time.monotonic())

    async def snapshot_json(self) -> str:
        """Tick timeouts and return the current screen."""
        async with self._lock:
            now = time.monotonic()
            self._session.tick(now)
            return self._compose(now).to_json()

    async def choose_json(self, zone: int) -> str:
        """Apply a locked zone. Model work continues after the response."""
        async with self._lock:
            now = time.monotonic()
            self._session.tick(now)
            outcome = self._session.choose(zone, now)
            if outcome.run_model:
                self._session.begin_wait()
                generation = self._session.generation()
                turn = self._session.turn_view()
                self._task = asyncio.create_task(self._complete(generation, turn))
            return self._compose(now).to_json()

    async def wait_for_model(self) -> None:
        """Wait until the in-flight model call has been applied or dropped."""
        if self._task is not None:
            await self._task

    async def _complete(self, generation: int, turn: TurnView) -> None:
        user = self._user_prompt(turn)
        kiosk_event(f"llm: envoi\n{user}")
        try:
            completion = await self._client.complete(
                system=self._system,
                user=user,
                schema_text=self._schema_text,
                schema_name=self._runtime.schema_name,
                max_tokens=self._runtime.chat_max_tokens,
                timeout_sec=self._runtime.request_timeout_sec,
            )
            kiosk_event(f"llm: reponse\n{completion.content}")
            step = parse_step(
                completion.content,
                max_choices=self._flow.choice_slots - 1,
                max_label_chars=self._flow.max_label_chars,
            )
        except (StepParseError, LlmTimeout, LlmResponseError, ValueError) as error:
            kiosk_event(f"llm: echec {type(error).__name__}")
            await self._fail(generation)
            return
        async with self._lock:
            if generation != self._session.generation():
                return
            self._session.apply_step(step, time.monotonic())

    async def _fail(self, generation: int) -> None:
        async with self._lock:
            if generation != self._session.generation():
                return
            self._session.apply_error(time.monotonic())

    def _compose(self, now: float) -> SessionSnapshot:
        state = self._session.view_state(now)
        health = self._health.snapshot()
        return SessionSnapshot(
            view=state,
            timeout_reading_label=self._flow.timeout_reading_label,
            timeout_idle_label=self._flow.timeout_idle_label,
            finish_map_label=self._flow.finish_map_label,
            stand_pins=self._pins(state.stand_indexes),
            lamp=_lamp(health, state.busy),
            lamp_detail=health.detail,
        )

    def _pins(self, stand_indexes: list[int]) -> list[StandPinView]:
        pins: list[StandPinView] = []
        for index in stand_indexes:
            record = self._stands_by_index.get(index)
            if record is None:
                continue
            pins.append(
                StandPinView(
                    index=record.index,
                    title=record.title,
                    x=record.map_pin.x,
                    y=record.map_pin.y,
                )
            )
        return pins

    def _user_prompt(self, turn: TurnView) -> str:
        name = "first_turn.md" if turn.opening else "next_turn.md"
        return self._prompts.render(
            name,
            {
                "guide_alias": turn.guide_alias,
                "guide_voice": turn.guide_voice,
                "history_block": turn.history_block,
                "last_choice": turn.last_choice,
            },
        )


def _lamp(health: LlmHealthSnapshot, busy: bool) -> LlmLamp:
    if not health.server_up:
        return LlmLamp.off
    if busy:
        return LlmLamp.busy
    return health.lamp
