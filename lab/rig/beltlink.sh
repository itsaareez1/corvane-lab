#!/bin/sh
# Start the broker with the settings from the firmware, then the bridge.
CONF=/opt/rig/mosquitto-2.3.1.conf
if [ -f /tmp/hardened ]; then
  mosquitto_passwd -c -b /tmp/pw beltlinkd "$(cat /tmp/hardened)"
  chmod 644 /tmp/pw
  CONF=/opt/rig/mosquitto-fixed.conf
fi
mosquitto -c $CONF > /tmp/mosquitto.log 2>&1 &
sleep 1
exec python3 /opt/rig/bridge.py
