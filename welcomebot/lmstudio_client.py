"""LM Studio chat client. Constructed only from the composition root."""

import json

import httpx

from welcomebot.completion_reader import read_completion
from welcomebot.kiosk_event import kiosk_event
from welcomebot.llm_completion import LlmCompletion
from welcomebot.llm_response_error import LlmResponseError
from welcomebot.llm_runtime_expectations import LlmRuntimeExpectations
from welcomebot.llm_timeout import LlmTimeout
from welcomebot.llm_settings import LlmSettings
from welcomebot.llm_urls import (
    chat_completions_url,
    model_load_url,
    model_unload_url,
    models_v1_url,
    native_models_url,
)
from welcomebot.model_load_parser import parse_model_load_plan
from welcomebot.model_load_plan import ModelLoadPlan


class LmStudioClient:
    """Sends structured-output chats with reasoning left on at the configured effort."""

    def __init__(
        self,
        settings: LlmSettings,
        runtime: LlmRuntimeExpectations,
        http: httpx.AsyncClient,
    ) -> None:
        self._settings = settings
        self._runtime = runtime
        self._http = http
        self._busy = 0
        self._aligned = False
        self._schemas: dict[str, dict[str, str]] = {}

    async def complete(
        self,
        *,
        system: str,
        user: str,
        schema_text: str,
        schema_name: str,
        max_tokens: int,
        reasoning_effort: str = "",
        timeout_sec: float,
    ) -> LlmCompletion:
        """Post one chat and return assistant content plus finish reason."""
        self._busy += 1
        try:
            return await self._post_chat(
                system=system,
                user=user,
                schema_text=schema_text,
                schema_name=schema_name,
                max_tokens=max_tokens,
                reasoning_effort=reasoning_effort or self._runtime.reasoning_effort,
                timeout_sec=timeout_sec,
            )
        except httpx.HTTPError as error:
            raise _as_llm_error(error) from error
        finally:
            self._busy -= 1

    def busy(self) -> bool:
        """True while a chat request is still open."""
        return self._busy > 0

    async def _post_chat(
        self,
        *,
        system: str,
        user: str,
        schema_text: str,
        schema_name: str,
        max_tokens: int,
        reasoning_effort: str,
        timeout_sec: float,
    ) -> LlmCompletion:
        response = await self._http.post(
            chat_completions_url(self._settings.base_url),
            headers=self._headers(),
            content=_chat_body(
                model=self._settings.model,
                system=system,
                user=user,
                schema=self._schema(schema_text),
                schema_name=schema_name,
                max_tokens=max_tokens,
                temperature=self._runtime.temperature,
                reasoning_effort=reasoning_effort,
            ),
            timeout=httpx.Timeout(timeout_sec, connect=self._runtime.connect_timeout_sec),
        )
        response.raise_for_status()
        return read_completion(response.text)

    async def ensure_loaded(self) -> None:
        """Unload a wrong model and load the configured one. Once per process."""
        if self._aligned:
            return
        try:
            payload = await self._model_list()
            plan = parse_model_load_plan(
                payload,
                self._settings.model,
                self._runtime.context_tokens,
            )
            if plan.already_ready:
                kiosk_event(f"modele deja charge: {self._settings.model}")
            else:
                await self._swap_model(plan)
        except httpx.HTTPError as error:
            raise _as_llm_error(error) from error
        self._aligned = True

    async def fetch_models(self) -> str:
        """GET the native model list."""
        try:
            response = await self._http.get(
                native_models_url(self._settings.base_url),
                headers=self._headers(),
            )
            response.raise_for_status()
        except httpx.HTTPError as error:
            raise _as_llm_error(error) from error
        return response.text

    async def aclose(self) -> None:
        """Close the shared HTTP client."""
        await self._http.aclose()

    async def _model_list(self) -> str:
        try:
            return await self._get(models_v1_url(self._settings.base_url))
        except httpx.HTTPError:
            return await self._get(native_models_url(self._settings.base_url))

    async def _swap_model(self, plan: ModelLoadPlan) -> None:
        for instance_id in plan.unload_ids:
            await self._unload(instance_id)
        await self._send(
            model_load_url(self._settings.base_url),
            json.dumps(
                {
                    "model": self._settings.model,
                    "context_length": self._runtime.context_tokens,
                }
            ),
        )
        kiosk_event(
            f"modele charge: {self._settings.model} contexte {self._runtime.context_tokens}"
        )

    async def _unload(self, instance_id: str) -> None:
        await self._send(
            model_unload_url(self._settings.base_url),
            json.dumps({"instance_id": instance_id}),
        )
        kiosk_event(f"modele decharge: {instance_id}")

    async def _get(self, url: str) -> str:
        response = await self._http.get(url, headers=self._headers())
        response.raise_for_status()
        return response.text

    async def _send(self, url: str, body: str) -> None:
        response = await self._http.post(url, headers=self._headers(), content=body)
        response.raise_for_status()

    def _schema(self, schema_text: str) -> dict[str, str]:
        cached = self._schemas.get(schema_text)
        if cached is not None:
            return cached
        parsed = json.loads(schema_text)
        if not isinstance(parsed, dict):
            raise ValueError("response schema must be a JSON object")
        self._schemas[schema_text] = parsed
        return parsed

    def _headers(self) -> dict[str, str]:
        return {
            "Authorization": f"Bearer {self._settings.api_key}",
            "Content-Type": "application/json",
        }


def _chat_body(
    *,
    model: str,
    system: str,
    user: str,
    schema: dict[str, str],
    schema_name: str,
    max_tokens: int,
    temperature: float,
    reasoning_effort: str,
) -> str:
    body = {
        "model": model,
        "temperature": temperature,
        "max_tokens": max_tokens,
        "reasoning_effort": reasoning_effort,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        "response_format": {
            "type": "json_schema",
            "json_schema": {
                "name": schema_name,
                "strict": True,
                "schema": schema,
            },
        },
    }
    return json.dumps(body)


def _as_llm_error(error: httpx.HTTPError) -> LlmTimeout | LlmResponseError:
    if isinstance(error, httpx.TimeoutException):
        return LlmTimeout(type(error).__name__)
    if isinstance(error, httpx.HTTPStatusError):
        return LlmResponseError(f"HTTP {error.response.status_code}")
    return LlmResponseError(type(error).__name__)
