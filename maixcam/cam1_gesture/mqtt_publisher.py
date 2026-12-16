"""Minimal MQTT publish helper (stdlib sockets, QoS 0)."""

import select
import socket
import struct


class MqttPublisher:
    """Publish UTF-8 payloads to an MQTT broker without third-party deps."""

    def __init__(self, host: str, port: int, client_id: str = "welcomebot-maixcam") -> None:
        self._host = host
        self._port = port
        self._client_id = client_id
        self._sock: socket.socket | None = None

    def connect(self) -> None:
        """Open a TCP connection and send an MQTT CONNECT packet."""
        self.close()
        sock = socket.create_connection((self._host, self._port), timeout=0.4)
        sock.settimeout(0.4)
        # Keepalive 0: publishes happen only while a hand is in frame.
        # A 60s keepalive let the broker FIN the socket; later sends stayed
        # on that half-closed session and the Pi never saw the digit.
        payload = self._encode_string("MQTT") + bytes([0x04, 0x02, 0x00, 0x00])
        payload += self._encode_string(self._client_id)
        packet = bytes([0x10]) + self._encode_remaining_length(len(payload)) + payload
        sock.sendall(packet)
        ack = sock.recv(4)
        if len(ack) < 4 or ack[0] != 0x20 or ack[3] != 0x00:
            sock.close()
            raise ConnectionError("MQTT CONNECT rejected by broker")
        self._sock = sock

    def publish(self, topic: str, payload: str) -> None:
        """Publish a QoS0 UTF-8 message on topic."""
        if self._sock is None or self._peer_gone():
            self.connect()
        assert self._sock is not None
        body = self._encode_string(topic) + payload.encode("utf-8")
        packet = bytes([0x30]) + self._encode_remaining_length(len(body)) + body
        try:
            self._sock.sendall(packet)
        except OSError:
            self.connect()
            assert self._sock is not None
            self._sock.sendall(packet)

    def close(self) -> None:
        """Close the broker socket if open."""
        if self._sock is not None:
            try:
                self._sock.close()
            except OSError:
                pass
            self._sock = None

    def _peer_gone(self) -> bool:
        """True when the broker already closed the TCP session."""
        sock = self._sock
        if sock is None:
            return True
        try:
            readable, _writable, errored = select.select([sock], [], [sock], 0)
        except OSError:
            return True
        if errored or not readable:
            return bool(errored)
        previous = sock.gettimeout()
        try:
            sock.settimeout(0.0)
            while True:
                try:
                    chunk = sock.recv(16)
                except (BlockingIOError, TimeoutError):
                    return False
                except OSError:
                    return True
                if len(chunk) == 0:
                    return True
        finally:
            sock.settimeout(previous)

    def _encode_string(self, value: str) -> bytes:
        data = value.encode("utf-8")
        return struct.pack("!H", len(data)) + data

    def _encode_remaining_length(self, length: int) -> bytes:
        out = bytearray()
        remaining = length
        while True:
            digit = remaining % 128
            remaining //= 128
            if remaining > 0:
                digit |= 0x80
            out.append(digit)
            if remaining == 0:
                break
        return bytes(out)
