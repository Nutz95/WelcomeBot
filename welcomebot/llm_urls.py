"""LM Studio URL helpers from WELCOMEBOT_LLM_BASE_URL."""


def chat_completions_url(base_url: str) -> str:
    """OpenAI-compatible chat endpoint."""
    return base_url.rstrip("/") + "/chat/completions"


def native_models_url(base_url: str) -> str:
    """Native model list, including loaded context length."""
    return _root(base_url) + "/api/v0/models"


def models_v1_url(base_url: str) -> str:
    """Native v1 model list, including loaded instance ids."""
    return _root(base_url) + "/api/v1/models"


def model_load_url(base_url: str) -> str:
    """Load one model with an explicit context length."""
    return _root(base_url) + "/api/v1/models/load"


def model_unload_url(base_url: str) -> str:
    """Unload one loaded instance. Used only once, at startup."""
    return _root(base_url) + "/api/v1/models/unload"


def _root(base_url: str) -> str:
    root = base_url.rstrip("/")
    if root.endswith("/v1"):
        return root[: -len("/v1")]
    return root
