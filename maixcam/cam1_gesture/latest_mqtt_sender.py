"""Background MQTT sender that keeps only the newest payload.

The camera loop must not wait on the broker. A hand detection used to block
the preview for the whole TCP timeout.
"""

from __future__ import annotations

import threading
import time

from mqtt_publisher import MqttPublisher


class LatestMqttSender:
    """Publish the latest payload from a daemon thread."""

    def __init__(self, publisher: MqttPublisher, topic: str) -> None:
        self._publisher = publisher
        self._topic = topic
        self._lock = threading.Lock()
        self._pending: str | None = None
        self._stop = False
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()

    def submit(self, payload: str) -> None:
        """Replace any unsent payload. Returns immediately."""
        with self._lock:
            self._pending = payload

    def _run(self) -> None:
        while not self._stop:
            payload = self._take()
            if payload is None:
                time.sleep(0.02)
                continue
            try:
                self._publisher.publish(self._topic, payload)
            except OSError as error:
                print(f"mqtt publish failed: {error}")
                time.sleep(0.3)

    def _take(self) -> str | None:
        with self._lock:
            payload = self._pending
            self._pending = None
            return payload
