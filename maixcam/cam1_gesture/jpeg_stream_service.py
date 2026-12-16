"""Start Maix JpegStreamer when HAL is present and push preview frames."""

import traceback

from streamable_frame import StreamableFrame

try:
    from maix import http as maix_http
except ImportError as error:  # pragma: no cover - host without Maix HAL
    maix_http = None
    _IMPORT_ERROR = f"from maix import http failed: {error!r}"
else:
    _IMPORT_ERROR = ""


class JpegStreamService:
    """Hold a live MJPEG streamer bound to the camera HTTP port."""

    def __init__(self, host: str = "0.0.0.0", port: int = 8000) -> None:
        self._host = host
        self._port = port
        self._last_error = _IMPORT_ERROR
        self._streamer = self._try_open_streamer()

    @property
    def enabled(self) -> bool:
        """True when a hardware JpegStreamer was created."""
        return self._streamer is not None

    @property
    def last_error(self) -> str:
        """Last open failure reason (empty when enabled)."""
        return self._last_error

    def write(self, frame: StreamableFrame) -> None:
        """Push the latest clean frame into the MJPEG stream (no-op off-device)."""
        if self._streamer is None:
            return
        self._streamer.write(frame)

    def _try_open_streamer(self):
        if maix_http is None:
            self._last_error = _IMPORT_ERROR or "maix.http unavailable"
            print(f"jpeg stream disabled: {self._last_error}")
            return None
        try:
            streamer = maix_http.JpegStreamer()
            streamer.start()
            print(f"jpeg stream http://{streamer.host()}:{streamer.port()}/stream")
            self._last_error = ""
            return streamer
        except Exception as error:  # pragma: no cover - device HAL errors
            self._last_error = f"{type(error).__name__}: {error}"
            print(f"jpeg stream open failed: {self._last_error}")
            traceback.print_exc()
            return None
