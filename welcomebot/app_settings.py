"""Process-environment settings for the host WelcomeBot app."""

from dataclasses import dataclass
import os


@dataclass(frozen=True)
class AppSettings:
    """Runtime knobs loaded from environment variables."""

    mqtt_host: str
    mqtt_port: int
    mqtt_topic_gesture: str
    cam_stream_url: str
    display_orientation: str
    choice_hold_sec: float
    choice_idle_sec: float
    ui_profile: str
    ui_poll_ms: int

    @staticmethod
    def from_env() -> "AppSettings":
        """Build settings from WELCOMEBOT_* environment variables."""
        mqtt_host = os.environ.get("WELCOMEBOT_MQTT_HOST", "127.0.0.1")
        mqtt_port = int(os.environ.get("WELCOMEBOT_MQTT_PORT", "1883"))
        topic = os.environ.get(
            "WELCOMEBOT_MQTT_TOPIC_GESTURE",
            "welcomebot/cam/gesture",
        )
        cam_base = os.environ.get("WELCOMEBOT_CAM_BASE_URL", "http://192.168.4.3:8000")
        stream_path = os.environ.get("WELCOMEBOT_CAM_MJPEG_PATH", "/stream")
        orientation = os.environ.get("WELCOMEBOT_DISPLAY_ORIENTATION", "portrait")
        hold_sec = float(os.environ.get("WELCOMEBOT_CHOICE_HOLD_SEC", "3"))
        idle_sec = float(os.environ.get("WELCOMEBOT_CHOICE_IDLE_SEC", "5"))
        profile = os.environ.get("WELCOMEBOT_UI_PROFILE", "desktop").strip().lower()
        if profile not in {"desktop", "kiosk"}:
            profile = "desktop"
        poll_default = "250" if profile == "kiosk" else "200"
        poll_ms = int(os.environ.get("WELCOMEBOT_UI_POLL_MS", poll_default))
        return AppSettings(
            mqtt_host=mqtt_host,
            mqtt_port=mqtt_port,
            mqtt_topic_gesture=topic,
            cam_stream_url=f"{cam_base.rstrip('/')}{stream_path}",
            display_orientation=orientation,
            choice_hold_sec=hold_sec,
            choice_idle_sec=idle_sec,
            ui_profile=profile,
            ui_poll_ms=max(50, poll_ms),
        )
