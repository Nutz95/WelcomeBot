"""Records the stand strategy without opening a real session."""


class FakeBriefingSink:
    """Stand-in for the kiosk dialogue during the one-shot profile."""

    def __init__(self) -> None:
        self.briefing = ""
        self.opened = False

    def set_briefing(self, briefing: str) -> None:
        """Store the generated strategy."""
        self.briefing = briefing

    def open_for_visitors(self) -> None:
        """Record that the salon was allowed to open."""
        self.opened = True
