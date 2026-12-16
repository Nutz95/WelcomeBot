"""MQTT publisher reconnects after the broker closes the socket."""

import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "maixcam" / "cam1_gesture"))
sys.path.insert(0, str(ROOT / "tests"))

from fakes.fake_mqtt_broker import FakeMqttBroker
from mqtt_publisher import MqttPublisher


def test_publish_reconnects_after_broker_fin() -> None:
    broker = FakeMqttBroker()
    publisher = MqttPublisher("127.0.0.1", broker.port, client_id="test-cam")
    try:
        publisher.publish("welcomebot/cam/gesture", '{"digit":2}')
        time.sleep(0.15)
        publisher.publish("welcomebot/cam/gesture", '{"digit":3}')
        assert broker.accepts >= 2
    finally:
        publisher.close()
        broker.close()
