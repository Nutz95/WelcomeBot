"""No JSON object could be recovered from model text."""


class JsonExtractError(ValueError):
    """Raised when thinking text or fences hide no JSON object."""
