"""Opaque frame type accepted by the device MJPEG writer."""

from typing import Protocol


class StreamableFrame(Protocol):
    """Maix image (or compatible buffer) pushed into JpegStreamer.write."""
