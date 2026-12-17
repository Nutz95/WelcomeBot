"""LM Studio connection settings from the environment."""

from dataclasses import dataclass
import os


@dataclass(frozen=True)
class LlmSettings:
    """Base URL, API key, and model id. The key stays out of logs and git."""

    base_url: str
    api_key: str
    model: str

    @staticmethod
    def from_env() -> "LlmSettings":
        """Build settings from WELCOMEBOT_LLM_* variables."""
        base_url = os.environ.get("WELCOMEBOT_LLM_BASE_URL", "http://127.0.0.1:1234/v1")
        api_key = os.environ.get("WELCOMEBOT_LLM_API_KEY", "")
        model = os.environ.get("WELCOMEBOT_LLM_MODEL", "")
        return LlmSettings(
            base_url=base_url.rstrip("/"),
            api_key=api_key,
            model=model.strip(),
        )
