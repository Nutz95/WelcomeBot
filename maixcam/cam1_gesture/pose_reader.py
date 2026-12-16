"""Read a body pose; Maix HAL when present."""

from __future__ import annotations

import time
import traceback

from jpeg_stream_service import JpegStreamService
from pose_sample import PoseSample
from pose_source_port import PoseSourcePort

try:
    from maix_pose_backend import MaixPoseBackend
except ImportError as error:  # pragma: no cover - host without Maix HAL
    MaixPoseBackend = None
    _MAIX_IMPORT_ERROR = error
else:
    _MAIX_IMPORT_ERROR = None


class PoseReader:
    """Poll YOLO pose and publish the largest facing skeleton."""

    def __init__(
        self,
        display=None,
        stream: JpegStreamService | None = None,
    ) -> None:
        self._display = display
        self._stream = stream
        self._maix: PoseSourcePort | None = self._open_maix()

    def read(self) -> PoseSample | None:
        """Return the current pose sample, or None when the camera is down."""
        if self._maix is not None:
            return self._maix.read()
        time.sleep(0.05)
        return None

    def _open_maix(self) -> PoseSourcePort | None:
        if MaixPoseBackend is None:
            print(f"pose backend unavailable: {_MAIX_IMPORT_ERROR}")
            return None
        if self._display is None:
            print("pose backend skipped: display not provided")
            return None
        try:
            return MaixPoseBackend(display=self._display, stream=self._stream)
        except Exception as error:  # pragma: no cover - device HAL errors
            print(f"pose backend failed to start: {type(error).__name__}: {error}")
            traceback.print_exc()
            raise
