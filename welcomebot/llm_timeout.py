"""The model did not answer before the request timeout."""


class LlmTimeout(Exception):
    """Raised when a chat or model call exceeds its timeout."""
