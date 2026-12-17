"""Background checks: server, loaded model, context size, JSON answers."""

import asyncio
import time

from welcomebot.flow_settings import FlowSettings
from welcomebot.llm_backend import LlmBackend
from welcomebot.llm_health_snapshot import LlmHealthSnapshot
from welcomebot.llm_lamp import LlmLamp
from welcomebot.llm_response_error import LlmResponseError
from welcomebot.llm_timeout import LlmTimeout
from welcomebot.llm_runtime_expectations import LlmRuntimeExpectations
from welcomebot.model_load_parser import parse_model_load
from welcomebot.model_load_state import ModelLoadState
from welcomebot.probe_result import probe_accepted


class LmStudioHealth:
    """Polls the model list often and the JSON probe on a slower cadence."""

    def __init__(
        self,
        client: LlmBackend,
        runtime: LlmRuntimeExpectations,
        flow: FlowSettings,
        model_id: str,
        probe_system: str,
        probe_user: str,
        probe_schema: str,
    ) -> None:
        self._client = client
        self._runtime = runtime
        self._flow = flow
        self._model_id = model_id
        self._probe_system = probe_system
        self._probe_user = probe_user
        self._probe_schema = probe_schema
        self._last_probe = 0.0
        self._structured_ok = False
        self._probe_note = ""
        self._current = self._snapshot(LlmLamp.off, flow.llm_detail_checking)

    def snapshot(self) -> LlmHealthSnapshot:
        """Return the last completed check."""
        return self._current

    async def loop(self) -> None:
        """Refresh until the task is cancelled."""
        while True:
            await self.refresh()
            await asyncio.sleep(self._runtime.models_interval_sec)

    async def refresh(self) -> None:
        """Check the server, then the JSON probe when the model is ready."""
        try:
            payload = await self._client.fetch_models()
        except (LlmTimeout, LlmResponseError):
            self._structured_ok = False
            self._current = self._snapshot(LlmLamp.off, self._flow.llm_detail_down)
            return
        try:
            state = parse_model_load(payload, self._model_id)
        except ValueError:
            self._structured_ok = False
            self._current = self._snapshot(LlmLamp.warn, self._flow.llm_detail_model_list)
            return
        await self._maybe_probe(state.found and state.loaded)
        self._current = self._from_state(state)

    async def _maybe_probe(self, model_ready: bool) -> None:
        if not model_ready:
            self._structured_ok = False
            return
        if self._client.busy():
            return
        now = time.monotonic()
        wait = self._runtime.probe_interval_sec if self._structured_ok else self._runtime.probe_retry_sec
        if self._last_probe != 0.0 and now - self._last_probe < wait:
            return
        self._last_probe = now
        try:
            completion = await self._client.complete(
                system=self._probe_system,
                user=self._probe_user,
                schema_text=self._probe_schema,
                schema_name=self._runtime.probe_schema_name,
                max_tokens=self._runtime.probe_max_tokens,
                timeout_sec=self._runtime.request_timeout_sec,
            )
        except (LlmTimeout, LlmResponseError, ValueError) as error:
            self._structured_ok = False
            self._probe_note = str(error) or type(error).__name__
            return
        self._structured_ok = probe_accepted(completion.content)
        self._probe_note = "" if self._structured_ok else "json"

    def _from_state(self, state: ModelLoadState) -> LlmHealthSnapshot:
        flow = self._flow
        if not state.found or not state.loaded:
            return self._snapshot(LlmLamp.warn, flow.llm_detail_not_loaded, server_up=True)
        if state.context_tokens < self._runtime.context_tokens:
            detail = flow.llm_detail_context.replace("{actual}", str(state.context_tokens))
            detail = detail.replace("{expected}", str(self._runtime.context_tokens))
            return self._snapshot(LlmLamp.warn, detail, server_up=True)
        if not self._structured_ok:
            return self._snapshot(LlmLamp.warn, self._bad_json_detail(), server_up=True)
        detail = flow.llm_detail_connected.replace("{context}", str(state.context_tokens))
        detail = detail.replace("{effort}", self._runtime.reasoning_effort)
        return self._snapshot(LlmLamp.ok, detail, server_up=True)

    def _bad_json_detail(self) -> str:
        base = self._flow.llm_detail_bad_json
        if self._probe_note == "":
            return base
        return f"{base} ({self._probe_note})"

    def _snapshot(
        self,
        lamp: LlmLamp,
        detail: str,
        server_up: bool = False,
    ) -> LlmHealthSnapshot:
        return LlmHealthSnapshot(lamp=lamp, server_up=server_up, detail=detail)
