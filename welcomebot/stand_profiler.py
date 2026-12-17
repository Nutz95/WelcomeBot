"""One-shot stand analysis run once at startup, with a rising token budget."""

from welcomebot.kiosk_dialogue import KioskDialogue
from welcomebot.kiosk_event import kiosk_event
from welcomebot.llm_completer import LlmCompleter
from welcomebot.llm_completion import LlmCompletion
from welcomebot.llm_response_error import LlmResponseError
from welcomebot.llm_timeout import LlmTimeout
from welcomebot.llm_runtime_expectations import LlmRuntimeExpectations
from welcomebot.profile_error import ProfileError
from welcomebot.prompt_book import PromptBook
from welcomebot.stand_profile_text import parse_stand_briefing
from welcomebot.step_parse_error import StepParseError

_TRUNCATED = frozenset({"length", "max_tokens"})


class StandProfiler:
    """Asks the model to group stands and plan analogy questions for teens."""

    def __init__(
        self,
        client: LlmCompleter,
        runtime: LlmRuntimeExpectations,
        prompts: PromptBook,
        profile_schema: str,
        stands_text: str,
    ) -> None:
        self._client = client
        self._runtime = runtime
        self._prompts = prompts
        self._profile_schema = profile_schema
        self._stands_text = stands_text
        self._system = ""
        self._user = ""

    async def load_into(self, dialogue: KioskDialogue) -> None:
        """Generate the briefing, raising the token cap when the reply is cut off."""
        self._system = self._prompts.render(
            "profile_system.md",
            {"profile_schema": self._profile_schema},
        )
        self._user = self._prompts.render("profile_user.md", {"stands": self._stands_text})
        tokens = self._runtime.profile_max_tokens
        while tokens <= self._runtime.profile_token_cap:
            briefing = await self._attempt(tokens)
            if briefing != "":
                dialogue.set_briefing(briefing)
                dialogue.open_for_visitors()
                return
            tokens += self._runtime.profile_token_step
        raise ProfileError("stand strategy exceeded the token cap")

    async def _attempt(self, tokens: int) -> str:
        kiosk_event(f"strategie: essai max_tokens={tokens}")
        try:
            return _briefing_or_empty(await self._ask(tokens))
        except LlmTimeout:
            kiosk_event("strategie: reponse tardive")
        try:
            return _briefing_or_empty(await self._ask(tokens))
        except LlmTimeout as error:
            raise ProfileError("stand strategy timed out") from error

    async def _ask(self, tokens: int) -> LlmCompletion:
        try:
            return await self._client.complete(
                system=self._system,
                user=self._user,
                schema_text=self._profile_schema,
                schema_name=self._runtime.profile_schema_name,
                max_tokens=tokens,
                reasoning_effort=self._runtime.profile_reasoning_effort,
                timeout_sec=self._runtime.profile_request_timeout_sec,
            )
        except (LlmResponseError, ValueError) as error:
            raise ProfileError(type(error).__name__) from error


def _briefing_or_empty(completion: LlmCompletion) -> str:
    if completion.finish_reason in _TRUNCATED:
        kiosk_event(f"strategie tronquee ({completion.finish_reason})")
        return ""
    try:
        return parse_stand_briefing(completion.content)
    except StepParseError as error:
        raise ProfileError("stand strategy was not the expected JSON") from error
