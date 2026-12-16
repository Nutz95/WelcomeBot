#!/bin/sh
# SSH debug runner — same CVI preload as main.py, plus optional launcher stop.
set -eu
cd "$(dirname "$0")"
export WELCOMEBOT_MQTT_HOST="${WELCOMEBOT_MQTT_HOST:-192.168.4.1}"
export LD_PRELOAD="/usr/bin/lib/libcviruntime.so:/usr/bin/lib/libcvikernel.so${LD_PRELOAD:+:$LD_PRELOAD}"
if [ "${WELCOMEBOT_CAM_STOP_LAUNCHER:-0}" = "1" ]; then
  killall launcher launcher_daemon 2>/dev/null || true
  sleep 0.3
fi
exec python3 main.py
