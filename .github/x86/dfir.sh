#!/bin/bash
# Chapter 38: the analysis machine without a network. Its image starts
# from Chapter 37's, so that one is built first. The evidence is made on
# the runner, as the chapter has every reader do, and then the chapter's
# check runs. The chapter's analysis itself isn't repeated.
. "$(dirname "$0")/lib.sh"

ch38() {
  docker compose build kali
  # Chapter 37's image copies one of Chapter 36's downloads.
  curl -fsSL --create-dirs -o emu/files/enterprise-attack-20.1.json \
    https://raw.githubusercontent.com/mitre-attack/attack-stix-data/master/enterprise-attack/enterprise-attack-20.1.json
  docker compose -p corvane-blue -f compose.ch37.yaml build kali-blue
  sudo modprobe tun || true
  ./dfir/fetch38.sh
  ../scripts/ch38/dfir.sh start
  local t=$SECONDS
  timeout 4800 ../scripts/ch38/dfir.sh week
  note "the week took $(( (SECONDS - t) / 60 )) minutes"
  docker exec kali-dfir bash -c \
    'vol --help | head -1; qemu-system-x86_64 --version | head -1
     [ -w /dev/kvm ] && echo "QEMU: kvm" || echo "QEMU: in software"'
}
diag_ch38() {
  docker exec kali-dfir bash -c 'ls -l /vm /vm/evidence; ip -o link'
}

lab ch38 60 docker exec -w /root/ch38 kali-dfir ./check.sh
finish
