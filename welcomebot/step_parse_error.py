"""The model text was not the structured step we asked for."""


class StepParseError(ValueError):
    """Raised when step JSON is missing or does not match the template."""
