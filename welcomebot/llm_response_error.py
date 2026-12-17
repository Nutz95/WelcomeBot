"""The chat HTTP body was not a usable assistant message."""


class LlmResponseError(ValueError):
    """Raised when completions JSON has no assistant content."""
