"""On-screen EXIT control geometry for MaixCam touchscreens."""

from exit_button_rect import ExitButtonRect


class ExitTouchButton:
    """Own the EXIT hit rectangle in camera frame coordinates."""

    def __init__(self, *, frame_width: int, frame_height: int) -> None:
        width = max(72, frame_width // 5)
        height = max(36, frame_height // 10)
        margin = 8
        self._rect = ExitButtonRect(
            x=max(0, frame_width - width - margin),
            y=margin,
            width=width,
            height=height,
        )

    @property
    def rect(self) -> ExitButtonRect:
        """Return the button rectangle in frame coordinates."""
        return self._rect

    def contains(self, x: int, y: int) -> bool:
        """True when the touch point is inside the EXIT button."""
        box = self._rect
        return (
            box.x <= x <= box.x + box.width
            and box.y <= y <= box.y + box.height
        )
