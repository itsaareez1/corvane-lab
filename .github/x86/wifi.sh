#!/bin/bash
# Chapter 26: the wireless lab with simulated radios. The kernel module
# goes onto the runner itself, as the chapter puts it into the Docker VM.
. "$(dirname "$0")/lib.sh"

ch26() {
  sudo apt-get update -q
  sudo apt-get install -y -q "linux-modules-extra-$(uname -r)" wireless-regdb
  docker compose build kali
  docker compose -p corvane-wifi -f compose.ch26.yaml up -d
  ../scripts/ch26/radios.sh up
  docker cp ../scripts/ch26/. kali-wifi:/root/ch26/
}

stage ch26 ch26 setup && chk ch26 300 ../scripts/ch26/check.sh
finish
