"""Background MQTT subscriber that fills GestureStore."""

from __future__ import annotations

import json

import paho.mqtt.client as mqtt

from welcomebot.app_settings import AppSettings
from welcomebot.gesture_store import GestureStore
from welcomebot.landmark_mqtt_point import LandmarkMqttPoint
from welcomebot.landmark_payload_parser import LandmarkPayloadParser


class MqttGestureBridge:
    """Subscribe to the pose topic and push samples into the store."""

    def __init__(self, settings: AppSettings, store: GestureStore) -> None:
        self._settings = settings
        self._store = store
        self._landmarks = LandmarkPayloadParser()
        self._client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
        self._client.on_connect = self._on_connect
        self._client.on_message = self._on_message

    def start(self) -> None:
        """Connect and start the network loop in a daemon thread."""
        self._client.connect_async(self._settings.mqtt_host, self._settings.mqtt_port, 60)
        self._client.loop_start()

    def stop(self) -> None:
        """Stop the network loop and disconnect."""
        self._client.loop_stop()
        self._client.disconnect()

    def _on_connect(
        self,
        client: mqtt.Client,
        _userdata: str | None,
        _flags: mqtt.ConnectFlags,
        _reason_code: mqtt.ReasonCode,
        _properties: mqtt.Properties | None = None,
    ) -> None:
        client.subscribe(self._settings.mqtt_topic_gesture)

    def _on_message(
        self,
        _client: mqtt.Client,
        _userdata: str | None,
        message: mqtt.MQTTMessage,
    ) -> None:
        raw = message.payload.decode("utf-8")
        parsed = json.loads(raw)
        if not isinstance(parsed, dict):
            return
        kind = str(parsed.get("kind", "")).strip()
        if kind != "pose":
            return
        landmarks_raw = parsed.get("landmarks")
        landmarks = self._landmarks.parse(
            self._coerce_landmarks(landmarks_raw if isinstance(landmarks_raw, list) else None)
        )
        self._store.update(
            kind=kind,
            confidence=float(parsed.get("confidence", 0.0)),
            frame_id=int(parsed.get("frame_id", 0)),
            ts_ms=int(parsed.get("ts_ms", 0)),
            frame_width=int(parsed.get("frame_width", 0)),
            frame_height=int(parsed.get("frame_height", 0)),
            arm_visible=parsed.get("arm_visible") is True,
            arm_angle_deg=self._angle_deg(parsed.get("arm_angle_deg")),
            landmarks=landmarks,
        )

    def _angle_deg(self, raw: int | float | None) -> float:
        """Read a pose angle, or 0 when the payload omits it."""
        if isinstance(raw, bool) or not isinstance(raw, (int, float)):
            return 0.0
        return float(raw)

    def _coerce_landmarks(
        self,
        raw: list[LandmarkMqttPoint] | None,
    ) -> list[LandmarkMqttPoint] | None:
        if raw is None:
            return None
        points: list[LandmarkMqttPoint] = []
        for item in raw:
            if not isinstance(item, dict):
                continue
            if "x" not in item or "y" not in item:
                continue
            point: LandmarkMqttPoint = {
                "x": float(item["x"]),
                "y": float(item["y"]),
                "z": float(item["z"]) if "z" in item else 0.0,
            }
            points.append(point)
        return points
