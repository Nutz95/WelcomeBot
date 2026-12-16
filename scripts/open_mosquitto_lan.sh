#!/bin/bash
# Allow MaixCam (USB/Wi-Fi) to publish to Mosquitto on the Pi.
# Run once on the Pi: bash open_mosquitto_lan.sh
set -euo pipefail
printf '%s\n' 'listener 1883 0.0.0.0' 'allow_anonymous true' | sudo tee /etc/mosquitto/conf.d/welcomebot.conf >/dev/null
sudo systemctl restart mosquitto
ss -ltnp | grep 1883 || true
echo "mosquitto-lan-ok"
