"""Draw and hit-test the EXIT control on the live camera frame."""

from exit_touch_button import ExitTouchButton
from streamable_frame import StreamableFrame

try:
    from maix import app, image, touchscreen
except ImportError as error:  # pragma: no cover - host CI without Maix HAL
    raise ImportError("maix HAL unavailable") from error


class ExitOverlay:
    """Paint EXIT and map presses through FIT_CONTAIN display coordinates."""

    _PAD = 28

    def __init__(self, *, display, frame_width: int, frame_height: int) -> None:
        self._disp = display
        self._cam_w = frame_width
        self._cam_h = frame_height
        self._btn = ExitTouchButton(frame_width=frame_width, frame_height=frame_height)
        self._ts = touchscreen.TouchScreen()

    def draw(self, frame: StreamableFrame) -> None:
        """Draw the EXIT pill on the frame."""
        box = self._btn.rect
        frame.draw_rect(
            box.x,
            box.y,
            box.width,
            box.height,
            color=image.COLOR_RED,
            thickness=-1,
        )
        frame.draw_string(
            box.x + 10,
            box.y + max(4, box.height // 4),
            "EXIT",
            color=image.COLOR_WHITE,
            scale=1.6,
            thickness=2,
        )

    def poll(self) -> None:
        """Request launcher exit when the EXIT control is pressed."""
        x, y, pressed = self._ts.read()
        if not pressed:
            return
        if self._hit(int(x), int(y)):
            print(f"EXIT pressed at {int(x)},{int(y)} — returning to launcher")
            app.set_exit_flag(True)

    def _hit(self, touch_x: int, touch_y: int) -> bool:
        if self._btn.contains(touch_x, touch_y):
            return True
        box = self._btn.rect
        try:
            mapped = image.resize_map_pos(
                self._cam_w,
                self._cam_h,
                int(self._disp.width()),
                int(self._disp.height()),
                image.Fit.FIT_CONTAIN,
                box.x,
                box.y,
                box.width,
                box.height,
            )
            origin_x = int(mapped[0])
            origin_y = int(mapped[1])
            width = int(mapped[2])
            height = int(mapped[3])
        except Exception:
            disp_w = int(self._disp.width())
            disp_h = int(self._disp.height())
            origin_x = int(disp_w * 0.68)
            origin_y = 0
            width = disp_w - origin_x
            height = max(48, int(disp_h * 0.22))
        return (
            origin_x - self._PAD <= touch_x <= origin_x + width + self._PAD
            and origin_y - self._PAD <= touch_y <= origin_y + height + self._PAD
        )
