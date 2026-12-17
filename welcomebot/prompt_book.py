"""Load prompt markdown once and fill {{placeholders}} from the caller."""

from pathlib import Path


class PromptBook:
    """Prompt files live under config/prompts and stay out of Python source."""

    def __init__(self, folder: Path) -> None:
        self._folder = folder
        self._texts: dict[str, str] = {}

    def render(self, name: str, values: dict[str, str]) -> str:
        """Replace every {{key}} in one prompt file. Leftovers are an error."""
        text = self._texts.get(name)
        if text is None:
            text = (self._folder / name).read_text(encoding="utf-8")
            self._texts[name] = text
        for key, value in values.items():
            text = text.replace("{{" + key + "}}", value)
        if "{{" in text:
            raise ValueError(f"prompt {name} has an unfilled placeholder")
        return text.strip()
