"""Entrypoint device MaixCam: MJPEG preview + pose MQTT + EXIT button.

MaixVision "Run" only copies main.py into /tmp/maixpy_run/ — we bootstrap
sys.path to the installed app dir so sibling modules resolve.
"""

from __future__ import annotations

import os
import sys
import time
import traceback
from pathlib import Path


def _bootstrap_app_path() -> str:
    """Put the real app directory on sys.path (MaixVision tmp run safe)."""
    here = Path(__file__).resolve().parent
    candidates = [
        here,
        Path("/maixapp/apps/welcomebot"),
        Path("/root/welcomebot-cam1-gesture"),
    ]
    for path in candidates:
        marker = path / "pose_event.py"
        if not marker.is_file():
            continue
        path_str = str(path)
        if path_str not in sys.path:
            sys.path.insert(0, path_str)
        if path != here:
            print(f"app modules loaded from {path_str}")
        return path_str
    print(
        "WARNING: pose_event.py not found next to main.py — "
        "install the app (Deploy-MaixCam -InstallApp) or run from the app folder"
    )
    if str(here) not in sys.path:
        sys.path.insert(0, str(here))
    return str(here)


_APP_DIR = _bootstrap_app_path()

# Before any import that pulls `maix` (jpeg_stream / pose backend).
from cvi_runtime_preloader import CviRuntimePreloader

CviRuntimePreloader().preload()

from jpeg_stream_service import JpegStreamService
from latest_mqtt_sender import LatestMqttSender
from launcher_releaser import LauncherReleaser
from mqtt_publisher import MqttPublisher
from pose_event import PoseEvent
from pose_reader import PoseReader

app = None
display = None
image = None
maix_time = None
_MAIX_IMPORT_ERROR = ""

try:
    from maix import app as app
    from maix import display as display
    from maix import image as image
except ImportError as error:  # pragma: no cover - host without Maix HAL
    _MAIX_IMPORT_ERROR = f"{type(error).__name__}: {error}"
    print(f"maix display/image import failed: {_MAIX_IMPORT_ERROR}")

try:
    from maix import time as maix_time
except ImportError:
    maix_time = None


def main() -> None:
    """Show splash, run stream + MQTT loop, EXIT returns to launcher."""
    LauncherReleaser().release_if_requested()

    mqtt_host = os.environ.get("WELCOMEBOT_MQTT_HOST", "192.168.4.1")
    mqtt_port = int(os.environ.get("WELCOMEBOT_MQTT_PORT", "1883"))
    topic = os.environ.get("WELCOMEBOT_MQTT_TOPIC_GESTURE", "welcomebot/cam/gesture")
    stream_port = int(os.environ.get("WELCOMEBOT_CAM_STREAM_PORT", "8000"))
    stream_enabled_env = os.environ.get("WELCOMEBOT_CAM_STREAM", "1").strip()

    print(f"welcomebot maixcam: mqtt={mqtt_host}:{mqtt_port} topic={topic}")
    print(f"app dir: {_APP_DIR}")
    if _MAIX_IMPORT_ERROR:
        print(f"hint: use device MaixPy python3, not a host/venv interpreter")

    disp = _open_display_with_splash()
    stream = None
    if stream_enabled_env not in {"0", "false", "FALSE", "no", "NO"}:
        stream = JpegStreamService(port=stream_port)
        print(f"jpeg stream enabled={stream.enabled} port={stream_port}")
        if not stream.enabled:
            print(f"jpeg stream error: {stream.last_error}")
    else:
        print("jpeg stream disabled by WELCOMEBOT_CAM_STREAM")

    reader = PoseReader(display=disp, stream=stream)
    sender = LatestMqttSender(MqttPublisher(mqtt_host, mqtt_port), topic)
    print(f"mqtt target (USB Pi broker by default): {mqtt_host}:{mqtt_port}")

    while not _should_exit():
        sample = reader.read()
        if sample is None:
            continue
        sender.submit(PoseEvent.from_sample(sample).to_json())


def _open_display_with_splash():
    if display is None or image is None:
        print(f"display HAL unavailable ({_MAIX_IMPORT_ERROR or 'maix not imported'})")
        return None
    disp = display.Display()
    splash = image.Image(disp.width(), disp.height())
    splash.draw_rect(0, 0, disp.width(), disp.height(), color=image.COLOR_BLACK, thickness=-1)
    splash.draw_string(
        12,
        max(12, disp.height() // 3),
        "WelcomeBot\nloading…\nEXIT top-right",
        color=image.COLOR_WHITE,
        scale=1.6,
        thickness=2,
    )
    disp.show(splash)
    return disp


def _should_exit() -> bool:
    if app is None:
        return False
    return bool(app.need_exit())


if __name__ == "__main__":
    try:
        main()
    except Exception:
        msg = traceback.format_exc()
        print(msg)
        if display is not None and image is not None and app is not None:
            try:
                disp = display.Display()
                err = image.Image(disp.width(), disp.height())
                err.draw_string(0, 0, msg[:800], color=image.COLOR_WHITE, scale=1.0)
                disp.show(err)
                while not app.need_exit():
                    if maix_time is not None:
                        maix_time.sleep_ms(100)
                    else:
                        time.sleep(0.1)
            except Exception:
                traceback.print_exc()
        raise
