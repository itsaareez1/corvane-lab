#!/bin/bash
# Chapter 26: the wireless lab with simulated radios. The kernel module
# goes onto the runner itself, as the chapter puts it into the Docker VM.
. "$(dirname "$0")/lib.sh"

ch26() {
  sudo apt-get update -q
  sudo apt-get install -y -q wireless-regdb iw
  # GitHub's kernel read the radio rules at boot, before they were
  # there. Without them no access point may send on 5 GHz.
  sudo iw reg reload
  # GitHub's kernel has no separate "extra" package; the module is there
  sudo modinfo mac80211_hwsim > /dev/null ||
    sudo apt-get install -y -q "linux-modules-extra-$(uname -r)"
  docker compose build kali
  docker compose -p corvane-wifi -f compose.ch26.yaml up -d
  ../scripts/ch26/radios.sh up
  docker cp ../scripts/ch26/. kali-wifi:/root/ch26/
}

diag_ch26() {
  sudo dmesg | grep -iE 'cfg80211|regulat' | tail -n 8
  docker exec kali-wifi iw reg get | head -n 12
  docker logs --tail 25 wap02
}
lab ch26 300 ../scripts/ch26/check.sh
finish
