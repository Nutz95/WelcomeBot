"""Local MQTT stand-in that accepts CONNECT then closes the socket."""

import socket
import threading


class FakeMqttBroker:
    """Count TCP sessions and FIN each one right after CONNACK."""

    def __init__(self) -> None:
        self.accepts = 0
        self._lock = threading.Lock()
        self._stop = False
        self._sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self._sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self._sock.bind(("127.0.0.1", 0))
        self._sock.listen(8)
        self._sock.settimeout(0.2)
        self._thread = threading.Thread(target=self._serve, daemon=True)
        self._thread.start()

    @property
    def port(self) -> int:
        """Bound TCP port."""
        return int(self._sock.getsockname()[1])

    def close(self) -> None:
        """Stop the accept loop and close the listen socket."""
        self._stop = True
        try:
            self._sock.close()
        except OSError:
            pass
        self._thread.join(timeout=1.0)

    def _serve(self) -> None:
        while not self._stop:
            try:
                conn, _addr = self._sock.accept()
            except OSError:
                continue
            with self._lock:
                self.accepts += 1
            self._ack_and_close(conn)

    def _ack_and_close(self, conn: socket.socket) -> None:
        try:
            conn.settimeout(1.0)
            conn.recv(128)
            conn.sendall(bytes([0x20, 0x02, 0x00, 0x00]))
            conn.shutdown(socket.SHUT_WR)
        except OSError:
            pass
        finally:
            conn.close()
